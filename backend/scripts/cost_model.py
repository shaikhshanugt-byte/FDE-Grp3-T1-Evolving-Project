"""Token and cost model for the Settlement Desk Copilot (increment 1.7).

Every input is a constant below with its source:
    M  measured (Bedrock CountTokens on the synthetic data pack, or the AWS Price List API)
    A  assumed (to replace with measurements)
Prices are AWS Price List API on-demand list prices for us-east-1, pulled 2026-12-31.
Claude models use the *Regional* (US geography) price, not Global, because constraint C4
keeps data in the approved region.

Run from backend/:  uv run python scripts/cost_model.py
The output is the source of the tables in docs/03-options/cost-model.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

USD_INR = 85.0  # A: illustrative FX
DAYS_PER_MONTH = 22  # Day 4 deck basis
VOLUMES = {  # breaks per business day
    "pilot team (135/day)": 135,  # A: problem statement scope-in
    "pilot slice, desk-wide (540/day)": 540,  # A: 45% of 1,200
    "whole desk (1,200/day)": 1_200,  # S: ops dashboard
}

# --------------------------------------------------------------------------- prices (M)
# USD per 1M tokens: (input, output, cache_read, cache_write)
PRICES = {
    "claude-haiku-5-5 (regional)": (0.11, 0.55, 0.011, 0.1375),
    "claude-sonnet-5-5 (regional)": (2.20, 11.00, 0.11, 2.75),
    "claude-haiku-5-5 (global)": (0.10, 0.50, 0.010, 0.125),
    "claude-sonnet-5-5 (global)": (2.00, 10.00, 0.10, 2.50),
    "claude-haiku-4-5 (regional)": (1.10, 5.50, 0.11, 1.375),
    "claude-sonnet-4-5 (regional)": (3.30, 16.50, 0.33, 4.125),  # backend's current default
    "nova-micro": (0.035, 0.14, 0.00875, 0.0),
    "nova-lite": (0.06, 0.24, 0.015, 0.0),
    "nova-pro": (0.80, 3.20, 0.20, 0.0),
}
KB_RETRIEVAL_PER_QUERY = 0.001  # M: AgentCore Knowledge-Base consumption-based retrieval
AOSS_OCU_HOUR = 0.24  # M: OpenSearch Serverless OCU-hour
AOSS_MIN_OCUS = 2  # A: 1 indexing + 1 search, redundancy off (confirm in calculator)
GUARDRAIL_PER_UNIT = 0.0006  # M: content 0.15 + topic 0.15 + PII 0.10 + grounding 0.10 per 1K
SFN_PER_TRANSITION = 0.000025  # A: Step Functions Standard, confirm in calculator
AGENTCORE_VCPU_HOUR = 0.0895  # M: Runtime consumption-based vCPU-hour
AGENTCORE_GB_HOUR = 0.00945  # M: Runtime consumption-based GB-hour
PLATFORM_FLOOR = 100.0  # A: Lambda, API Gateway, CloudWatch logs per month

# --------------------------------------------------------------------------- tokens
CLAUDE5_TOKENIZER_UPLIFT = 1.35  # A: newer tokenizer, up to ~1.35x Sonnet 4.5 counts
CLASSIFY_IN = 450  # M: CountTokens, 30 tickets, mean (433-477); 359 is a static prefix
PROPOSE_CONTEXT_IN = 600  # M: system + break + trade + masked SSI, mean of 30 tickets
SOP_CHUNKS_IN = 1_500  # A: 3 retrieved chunks x 500 tokens (only 2 small SOPs exist today)


@dataclass(frozen=True)
class Step:
    name: str
    tier: str  # "small" or "large"
    tokens_in: float
    tokens_out: float
    calls_per_break: float  # share of breaks x calls
    cached_in: float = 0.0  # input tokens served from cache (per call)
    write_cache: bool = False  # new input is written to the cache for the next call


@dataclass(frozen=True)
class Option:
    name: str
    steps: list[Step]
    kb_queries: float
    guardrail_units: float
    sfn_transitions: float = 0.0
    runtime_seconds: float = 0.0  # AgentCore Runtime active time per break
    fixed_monthly: dict[str, float] = field(default_factory=dict)


def _vector_floor() -> float:
    return AOSS_MIN_OCUS * AOSS_OCU_HOUR * 730


def options(sop_in: float = SOP_CHUNKS_IN) -> dict[str, Option]:
    floors = {"vector store (AOSS)": _vector_floor(), "platform (A)": PLATFORM_FLOOR}
    qa_in = 200 + sop_in  # A: system + question + retrieved chunks
    ctx = PROPOSE_CONTEXT_IN + sop_in
    loop_in = [ctx + 400 * k for k in range(6)]  # A: 6 calls, +400 tokens history per call
    return {
        "A. Knowledge-base copilot": Option(
            "A",
            [Step("answer a question (cited)", "large", qa_in, 300, 2.4)],  # 3 q x 80%
            kb_queries=2.4,
            guardrail_units=4.8,
            fixed_monthly=floors,
        ),
        "B. Deterministic workflow": Option(
            "B",
            [
                Step("classify (JSON)", "small", CLASSIFY_IN, 120, 1.05),  # 5% retries (A)
                Step("extract fields from email", "small", 700, 150, 0.22),  # 22% email (M)
                Step("propose + draft message", "large", ctx, 650, 0.90),  # 90% proceed (A)
            ],
            kb_queries=0.90,
            guardrail_units=2.0,
            sfn_transitions=12,
            fixed_monthly=floors,
        ),
        "C. Agent with approval gate": Option(
            "C",
            [Step(f"loop call {k + 1}", "large", n, 200, 1.0) for k, n in enumerate(loop_in)],
            kb_queries=1.5,
            guardrail_units=3.0,
            runtime_seconds=30,
            fixed_monthly=floors,
        ),
    }


def with_cache(opt: Option) -> Option:
    """Prompt caching on the agent loop: each call re-reads the previous call's context."""
    steps = []
    prev = 0.0
    for s in opt.steps:
        steps.append(replace(s, cached_in=prev, write_cache=True))
        prev = s.tokens_in
    return replace(opt, steps=steps)


def per_break(opt: Option, small: str, large: str, uplift: float) -> dict[str, float]:
    out: dict[str, float] = {}
    for s in opt.steps:
        model = small if s.tier == "small" else large
        p_in, p_out, p_read, p_write = PRICES[model]
        u = uplift if model.startswith("claude-") and "-5-" in model else 1.0
        fresh = (s.tokens_in - s.cached_in) * u
        cached = s.cached_in * u
        fresh_price = p_write if s.write_cache else p_in
        cost = fresh * fresh_price + cached * p_read + s.tokens_out * u * p_out
        out[s.name] = out.get(s.name, 0.0) + cost / 1e6 * s.calls_per_break
    out["knowledge-base retrieval"] = opt.kb_queries * KB_RETRIEVAL_PER_QUERY
    out["guardrails"] = opt.guardrail_units * GUARDRAIL_PER_UNIT
    if opt.sfn_transitions:
        out["step functions"] = opt.sfn_transitions * SFN_PER_TRANSITION
    if opt.runtime_seconds:
        hours = opt.runtime_seconds / 3600
        out["agentcore runtime"] = hours * (AGENTCORE_VCPU_HOUR + 2 * AGENTCORE_GB_HOUR)
    return out


def monthly(opt: Option, variable: float, per_day: int) -> float:
    return variable * per_day * DAYS_PER_MONTH + sum(opt.fixed_monthly.values())


BASE = ("claude-haiku-5-5 (regional)", "claude-sonnet-5-5 (regional)", CLAUDE5_TOKENIZER_UPLIFT)


def main() -> None:
    opts = options()
    print("== Per break, base (Claude Haiku 5.5 + Sonnet 5.5, regional, uplift 1.35)")
    totals = {}
    for name, opt in opts.items():
        lines = per_break(opt, *BASE)
        totals[name] = sum(lines.values())
        print(f"{name}: ${totals[name]:.4f} = Rs {totals[name] * USD_INR:.2f}")
        for k, v in lines.items():
            print(f"    {k:32s} ${v:.5f}")
    print("\n== Fixed per month (all options)")
    for k, v in opts["B. Deterministic workflow"].fixed_monthly.items():
        print(f"    {k:32s} ${v:,.2f}")
    print("\n== Monthly and yearly by volume")
    for vol, n in VOLUMES.items():
        row = []
        for name, opt in opts.items():
            m = monthly(opt, totals[name], n)
            row.append(
                f"{name[:2]} ${m:,.0f}/mo (Rs {m * 12 * USD_INR / 1e6:.2f}M/yr, "
                f"${m / (n * DAYS_PER_MONTH):.4f}/break all-in)"
            )
        print(f"{vol}: " + " | ".join(row))

    print("\n== Sensitivity on option B, per break variable (one change at a time)")
    b = opts["B. Deterministic workflow"]
    base_b = totals["B. Deterministic workflow"]
    cases = {
        "base": per_break(b, *BASE),
        "Nova line (Micro + Pro)": per_break(b, "nova-micro", "nova-pro", 1.0),
        "Nova Lite for classify, Sonnet 5.5 for drafting": per_break(
            b, "nova-lite", BASE[1], BASE[2]
        ),
        "backend default today (Haiku 4.5 + Sonnet 4.5)": per_break(
            b, "claude-haiku-4-5 (regional)", "claude-sonnet-4-5 (regional)", 1.0
        ),
        "global endpoints (breaks C4)": per_break(
            b, "claude-haiku-5-5 (global)", "claude-sonnet-5-5 (global)", BASE[2]
        ),
        "tokenizer uplift 1.0 (not 1.35)": per_break(b, BASE[0], BASE[1], 1.0),
        "retrieved SOP text doubles (3,000)": per_break(
            options(sop_in=3_000)["B. Deterministic workflow"], *BASE
        ),
        "Sonnet 5.5 for classify too": per_break(b, BASE[1], BASE[1], BASE[2]),
    }
    for k, v in cases.items():
        t = sum(v.values())
        print(f"    {k:50s} ${t:.4f} (Rs {t * USD_INR:.2f})  {t / base_b - 1:+.0%}")
    n = VOLUMES["pilot slice, desk-wide (540/day)"]
    floor_case = monthly(b, base_b, n) - _vector_floor() + 0.5  # KB consumption storage
    print(
        f"    {'AgentCore KB (consumption) instead of AOSS floor':50s} "
        f"monthly at 540/day ${floor_case:,.0f} vs ${monthly(b, base_b, n):,.0f}"
    )
    print(f"    {'volume x2 (1,080/day)':50s} monthly ${monthly(b, base_b, 2 * n):,.0f}")

    c = opts["C. Agent with approval gate"]
    c_cached = sum(per_break(with_cache(c), *BASE).values())
    print(
        f"\n== Option C with prompt caching on the loop: ${c_cached:.4f}/break "
        f"vs ${totals['C. Agent with approval gate']:.4f}"
    )
    roi_n = 540 * 250
    b_all_in = monthly(b, base_b, n) / (n * DAYS_PER_MONTH)
    print("\n== For ROI v1 (desk-wide slice, 540/day x 250 days)")
    print(
        f"    B all-in run cost per break ${b_all_in:.4f} = Rs {b_all_in * USD_INR:.2f}; "
        f"per year Rs {b_all_in * USD_INR * roi_n / 1e6:.2f}M"
    )


if __name__ == "__main__":
    main()
