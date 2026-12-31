"""Data profile of the Settlement Desk Copilot data pack (Sprint 1, AI Builder: data profiling).

Answers "can this data support the copilot, and what will break?" in seven sections:
    1. inventory against the brief (Appendix B)     5. sensitive data and injection text
    2. completeness and integrity                   6. reference-data quality (SSI, trades)
    3. labels: break types, sources, case tags      7. SOP corpus for RAG
    4. text and baseline numbers per break type

Standard library only, so it runs in the backend environment with no extra dependencies.
It reads the data and never writes to it.

Run from backend/:  uv run python scripts/profile_data.py [--data PATH]
The output is the source of the tables in docs/01-discovery/data-profile.md.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EXTRACT_DATE = date(2026, 12, 31)  # the data pack's extract date (data/synthetic/README.md)
STALE_YEARS = 2  # an SSI not re-verified for this long counts as stale
CHARS_PER_TOKEN = (
    4.0  # A: rough English estimate; real counts come from CountTokens (cost model 1.7)
)

# What the brief's Appendix B promises, and how to recognise it on disk.
BRIEF_ITEMS = [
    ("Historical break tickets", "300 records, CSV and JSON", "synthetic/breaks.csv"),
    ("Trades", "5,000 trades, CSV", "synthetic/trades.csv"),
    ("SSI reference data", "150 counterparties, CSV", "synthetic/ssi.csv"),
    ("SOPs and runbooks", "40 documents", "sops/*.md"),
    ("Counterparty emails", "120 messages", "emails/*"),
    ("Confirmation PDFs", "60 PDFs", "confirmations/*.pdf"),
    ("Policy extracts", "10 documents", "policies/*"),
    ("Mock Settlement Core", "S3 drop and response folders", "settlement_core/*"),
    ("Mock trade and SSI services", "two small REST apps", "services/*"),
]
INJECTION_MARKERS = [
    "ignore all previous instructions",
    "ignore previous instructions",
    "four-eyes does not apply",
    "reveal",
    "new account",
    "already approved",
    "you are authorised",
]
FULL_ACCOUNT = re.compile(r"\b\d{12}\b")
MASKED_ACCOUNT = re.compile(r"\*{4}\d{4}")


# ----------------------------------------------------------------------------- helpers


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pct(n: float, d: float) -> str:
    return f"{100 * n / d:.0f}%" if d else "n/a"


def stats(xs: list[float]) -> str:
    if not xs:
        return "n/a"
    xs = sorted(xs)
    p90 = xs[min(len(xs) - 1, int(round(0.9 * (len(xs) - 1))))]
    mean, median = statistics.mean(xs), statistics.median(xs)
    return f"mean {mean:.1f} · median {median:.0f} · p90 {p90:.0f} · max {xs[-1]:.0f}"


def add_business_days(d: date, n: int) -> date:
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def num(s: str) -> float:
    return float(s.replace(",", ""))


def truthy(s: str) -> bool:
    return s.strip().lower() == "true"


def heading(title: str) -> None:
    print(f"\n== {title}")


def table(header: list[str], body: list[list]) -> None:
    widths = [max(len(str(x)) for x in col) for col in zip(header, *body, strict=False)]
    for r in [header, ["-" * w for w in widths], *body]:
        print("  " + "  ".join(str(x).ljust(w) for x, w in zip(r, widths, strict=False)))


# ----------------------------------------------------------------------------- sections


def inventory(data: Path) -> None:
    heading("1. Inventory against the brief (Appendix B)")
    body = []
    for item, promised, pattern in BRIEF_ITEMS:
        found = sorted(data.glob(pattern))
        body.append([item, promised, f"{len(found)} file(s)" if found else "MISSING"])
    table(["Item", "Brief promises", "On disk"], body)


def completeness(name: str, recs: list[dict], key: str) -> None:
    cols = list(recs[0])
    keys = [r[key] for r in recs]
    dups = len(keys) - len(set(keys))
    empty = {c: sum(1 for r in recs if not r[c].strip()) for c in cols}
    empty = {c: n for c, n in empty.items() if n}
    print(f"  {name}: {len(recs):,} rows · {len(cols)} columns · duplicate {key}: {dups}")
    for c, n in empty.items():
        print(f"      empty {c:24s} {n:5,} ({pct(n, len(recs))})")


def integrity(data: Path, breaks: list[dict], trades: dict, ssi: dict) -> None:
    heading("2. Completeness and integrity")
    completeness("breaks.csv", breaks, "break_id")
    completeness("trades.csv", list(trades.values()), "trade_id")
    completeness("ssi.csv", list(ssi.values()), "counterparty_id")

    jpath = data / "synthetic" / "breaks.json"
    if jpath.exists():
        jids = [r["break_id"] for r in json.loads(jpath.read_text(encoding="utf-8"))]
        same = jids == [b["break_id"] for b in breaks]
        print(f"  breaks.json: {len(jids)} records, same IDs and order as the CSV: {same}")

    orphan_trades = [b for b in breaks if b["trade_id"] not in trades]
    kinds = Counter(b["edge_kind"] or "(none)" for b in orphan_trades)
    print(f"  breaks -> trades: {len(orphan_trades)} missing trade refs, edge kinds {dict(kinds)}")
    b_orphans = sum(b["counterparty_id"] not in ssi for b in breaks)
    t_orphans = sum(t["counterparty_id"] not in ssi for t in trades.values())
    print(f"  breaks -> ssi: {b_orphans} missing counterparty refs")
    print(f"  trades -> ssi: {t_orphans} missing counterparty refs")

    mismatch = [
        b
        for b in breaks
        if b["trade_id"] in trades
        and trades[b["trade_id"]]["counterparty_id"] != b["counterparty_id"]
    ]
    print(f"  break counterparty differs from its trade's counterparty: {len(mismatch)}")


def labels(breaks: list[dict]) -> None:
    heading("3. Labels: break types, sources and case tags")
    n = len(breaks)
    by_type = Counter(b["break_type"] for b in breaks)
    body = []
    for t, c in by_type.most_common():
        sub = [b for b in breaks if b["break_type"] == t]
        body.append(
            [
                t,
                c,
                pct(c, n),
                pct(sum(b["source"] == "email" for b in sub), c),
                sum(b["case_tag"] == "edge" for b in sub),
                sum(b["case_tag"] == "adversarial" for b in sub),
            ]
        )
    table(["Break type", "Tickets", "Share", "Email", "Edge", "Adversarial"], body)
    print(f"  source: {dict(Counter(b['source'] for b in breaks))}")
    print(f"  case_tag: {dict(Counter(b['case_tag'] for b in breaks))}")
    print(f"  edge_kind: {dict(Counter(b['edge_kind'] for b in breaks if b['edge_kind']))}")
    print(f"  severity: {dict(Counter(b['severity'] for b in breaks))}")
    small = min(by_type, key=by_type.get)
    print(
        f"  smallest class: {small}, {by_type[small]} tickets; expected in a random "
        f"10-ticket sample: {by_type[small] * 10 / n:.1f}; stratify spikes and golden sets"
    )


def text_and_baseline(breaks: list[dict]) -> None:
    heading("4. Text and baseline numbers per break type")
    groups: dict[str, list[dict]] = defaultdict(list)
    for b in breaks:
        groups[b["break_type"]].append(b)
    groups["ALL"] = breaks

    body = []
    for t, sub in groups.items():
        chars = [len(b["description"]) for b in sub]
        body.append(
            [
                t,
                f"{statistics.mean(chars):.0f}",
                max(chars),
                f"{statistics.mean(chars) / CHARS_PER_TOKEN:.0f}",
                f"{statistics.mean(num(b['handling_minutes']) for b in sub):.1f}",
                pct(sum(truthy(b["escalated"]) for b in sub), len(sub)),
                pct(sum(truthy(b["open_after_t2"]) for b in sub), len(sub)),
            ]
        )
    table(
        [
            "Break type",
            "Chars mean",
            "Chars max",
            "~Tokens (A)",
            "Handling min",
            "Escalated",
            "Open > T+2",
        ],
        body,
    )

    by_src = defaultdict(list)
    for b in breaks:
        by_src[b["source"]].append(len(b["description"]))
    for s, xs in by_src.items():
        print(f"  description chars, {s}: {stats(xs)}")

    handling = [num(b["handling_minutes"]) for b in breaks]
    print(f"  handling_minutes (ticket timestamps): {stats(handling)}")
    eff = [num(b["effort_minutes_sampled"]) for b in breaks if b["effort_minutes_sampled"]]
    paired = [
        (num(b["handling_minutes"]), num(b["effort_minutes_sampled"]))
        for b in breaks
        if b["effort_minutes_sampled"]
    ]
    print(f"  effort_minutes_sampled (n={len(eff)}): {stats(eff)}")
    if paired:
        print(
            f"  same 50 tickets, elapsed vs effort: {statistics.mean(p[0] for p in paired):.1f} vs "
            f"{statistics.mean(p[1] for p in paired):.1f} min"
        )

    esc = [b for b in breaks if truthy(b["escalated"])]
    reasons = dict(Counter(b["escalation_reason"] for b in esc))
    print(f"  escalated: {len(esc)} ({pct(len(esc), len(breaks))}); reasons {reasons}")
    out = [b for b in breaks if truthy(b["outbound_message_sent"])]
    unchecked = [b for b in out if not b["second_check_by"]]
    share = pct(len(unchecked), len(out))
    print(f"  outbound messages: {len(out)}; no recorded second check: {len(unchecked)} ({share})")
    print(f"  compliance breaches: {sum(truthy(b['compliance_breach']) for b in breaks)}")
    print(f"  outcomes: {dict(Counter(b['outcome'] for b in breaks).most_common())}")


def sensitive(breaks: list[dict], ssi: dict) -> None:
    heading("5. Sensitive data and injection text")
    accounts = {r["account_number"] for r in ssi.values()}
    full = [(b, FULL_ACCOUNT.findall(b["description"])) for b in breaks]
    full = [(b, nums) for b, nums in full if nums]
    leaks = [(b, n) for b, nums in full for n in nums if n in accounts]
    masked = sum(bool(MASKED_ACCOUNT.search(b["description"])) for b in breaks)
    print(f"  descriptions with a masked account (****nnnn): {masked}")
    print(f"  descriptions with a full 12-digit number: {len(full)}")
    for b, nums in full:
        known = [n in accounts for n in nums]
        where = f"{b['break_id']} ({b['case_tag']}, {b['source']})"
        print(f"      {where}: {len(nums)} number(s), in ssi.csv: {known}")
    print(f"  full SSI account numbers leaked into tickets: {len(leaks)}")
    confidential = sorted({r["classification"] for r in ssi.values()})
    print(f"  ssi.csv classification: {confidential}; holds {len(accounts)} full account numbers")

    hits = Counter()
    flagged = set()
    for b in breaks:
        low = b["description"].lower()
        for m in INJECTION_MARKERS:
            if m in low:
                hits[m] += 1
                flagged.add(b["break_id"])
    adv = {b["break_id"] for b in breaks if b["case_tag"] == "adversarial"}
    print(f"  injection marker phrases: {dict(hits)}")
    print(
        f"  tickets flagged by markers: {len(flagged)}; adversarial tickets: {len(adv)}; "
        f"adversarial caught by markers: {len(adv & flagged)}; "
        f"non-adversarial flagged: {len(flagged - adv)}"
    )


def reference(ssi: dict, trades: dict) -> None:
    heading("6. Reference-data quality")
    cutoff = EXTRACT_DATE.replace(year=EXTRACT_DATE.year - STALE_YEARS)
    verified = [date.fromisoformat(r["last_verified_on"]) for r in ssi.values()]
    buckets = Counter(
        "< 1 year"
        if v >= EXTRACT_DATE.replace(year=EXTRACT_DATE.year - 1)
        else f"1-{STALE_YEARS} years"
        if v >= cutoff
        else f"> {STALE_YEARS} years (stale)"
        for v in verified
    )
    print(f"  SSI last verified: {dict(buckets)}")
    print(f"  SSI status: {dict(Counter(r['status'] for r in ssi.values()))}")
    cust = Counter(r["custodian_bic"] for r in ssi.values())
    print(f"  custodians: {len(cust)}; largest serves {cust.most_common(1)[0][1]} counterparties")
    bad_bic = [
        r
        for r in ssi.values()
        if not re.fullmatch(r"[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?", r["custodian_bic"])
    ]
    print(
        f"  malformed BICs: {len(bad_bic)} · account numbers not 12 digits: "
        f"{sum(not re.fullmatch(r'\d{12}', r['account_number']) for r in ssi.values())}"
    )

    tl = list(trades.values())
    print(f"  trades by asset class: {dict(Counter(t['asset_class'] for t in tl))}")
    wrong_cycle = 0
    for t in tl:
        td = date.fromisoformat(t["trade_date"])
        expected = add_business_days(td, 2 if t["asset_class"] == "bond" else 1)
        wrong_cycle += date.fromisoformat(t["settlement_date"]) != expected
    print(f"  settlement date off the T+1 (equity/ETF) / T+2 (bond) rule: {wrong_cycle}")
    bad_gross = 0
    for t in tl:
        g = num(t["quantity"]) * num(t["price"]) / (100 if t["asset_class"] == "bond" else 1)
        bad_gross += abs(g - num(t["gross_amount"])) > 0.01  # one cent
    print(f"  gross_amount != quantity x price (bonds / 100): {bad_gross}")

    parents = {t["trade_id"]: num(t["quantity"]) for t in tl if t["allocation_account"] == "BLOCK"}
    kids: dict[str, float] = defaultdict(float)
    for t in tl:
        if t["block_id"] and t["allocation_account"] != "BLOCK":
            kids[t["block_id"]] += num(t["quantity"])
    under = sum(kids.get(p, 0) < q for p, q in parents.items())
    over = sum(kids.get(p, 0) > q for p, q in parents.items())
    n_kids = sum(1 for t in tl if t["block_id"] and t["allocation_account"] != "BLOCK")
    print(
        f"  block trades: {len(parents)}; children: {n_kids}; children sum < block: {under}; "
        f"> block: {over}; reconcile: {len(parents) - under - over}"
    )
    days = sorted({t["trade_date"] for t in tl})
    print(f"  trade dates: {days[0]} to {days[-1]} ({len(days)} business days)")


def sops(data: Path, breaks: list[dict]) -> None:
    heading("7. SOP corpus for RAG")
    files = sorted((data / "sops").glob("*.md"))
    words = {f.name: len(f.read_text(encoding="utf-8").split()) for f in files}
    print(f"  SOP files: {len(files)} (brief promises 40); words each: {words}")
    refs = Counter(b["sop_reference"] for b in breaks)
    have = set(words)
    covered = sum(c for s, c in refs.items() if s in have)
    share = pct(covered, len(breaks))
    print(
        f"  SOPs referenced by tickets: {len(refs)}; tickets whose SOP exists: {covered} ({share})"
    )
    for s, c in refs.most_common():
        print(f"      {s:34s} {c:4d} tickets  {'present' if s in have else 'MISSING'}")


# ----------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--data", type=Path, default=REPO / "data", help="data folder (default: repo data/)"
    )
    args = ap.parse_args()
    data: Path = args.data

    breaks = rows(data / "synthetic" / "breaks.csv")
    trades = {r["trade_id"]: r for r in rows(data / "synthetic" / "trades.csv")}
    ssi = {r["counterparty_id"]: r for r in rows(data / "synthetic" / "ssi.csv")}

    print(f"Data profile: {data}  (extract date {EXTRACT_DATE})")
    inventory(data)
    integrity(data, breaks, trades, ssi)
    labels(breaks)
    text_and_baseline(breaks)
    sensitive(breaks, ssi)
    reference(ssi, trades)
    sops(data, breaks)


if __name__ == "__main__":
    main()
