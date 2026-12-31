# Token and cost model (increment 1.7)

> **Synthetic project.** Prices are **real AWS list prices** for us-east-1, pulled from the AWS Price List
> API on 2026-12-31. Token counts are **measured** with Bedrock CountTokens on the
> [synthetic data pack](../../data/synthetic/README.md). Everything else is marked **A** (assumed).
> The model is code, so a reader can rerun it: `cd backend && uv run python scripts/cost_model.py`.

| | |
|---|---|
| Increment | 1.7: tokens per break by step, two or more AWS options costed |
| Method | Day 4 deck: cost is tokens × price, by step; write the assumptions first; one line per cost and one source per number; then sensitivity |
| Feeds | [Options matrix](options-matrix.md) (cost criterion) and [ROI v1](../02-value/README.md#roi-model-v1-increment-16) (run cost per break) |
| Pricing Calculator | Entry sheet in [§5](#5-pricing-calculator-entry-sheet-one-estimate-per-option). **Links are to be added** when the estimates are saved, because the calculator is an interactive web tool |

Markers:

| Marker | Meaning |
|---|---|
| **M** | Measured: CountTokens on the data pack, or the AWS Price List API |
| **S** | Said by the client |
| **A** | Assumed, with a plan to replace it |

---

## 1. Assumptions (inputs up top)

### Volume and money

| Input | Value | Marker | Source |
|---|---|---|---|
| Volume | 135 / 540 / 1,200 breaks a day (pilot team / pilot slice desk-wide / whole desk) | A / A / S | [Problem statement](../02-value/README.md#problem-statement-increment-15). The ops dashboard gives 1,200 |
| Business days | 22 a month | A | Day 4 basis |
| FX | ₹85 to the dollar | A | Illustrative |
| Region | us-east-1 (the sandbox account's region) | M | `aws configure get region`. The client's approved region is **unconfirmed**: see the open items |

### Model prices: on-demand, USD per 1M tokens (M: Price List API)

| Model | Input | Output | Cache read | Cache write | Used for |
|---|---|---|---|---|---|
| **Claude Haiku 5.5, Regional** | 0.11 | 0.55 | 0.011 | 0.1375 | **Base:** classify and extract |
| **Claude Sonnet 5.5, Regional** | 2.20 | 11.00 | 0.11 | 2.75 | **Base:** answer, propose and draft, agent loop |
| Claude Haiku 5.5 / Sonnet 5.5, Global | 0.10 / 2.00 | 0.50 / 10.00 | | | Sensitivity only. **Breaks C4** |
| Claude Haiku 4.5 / Sonnet 4.5, Regional | 1.10 / 3.30 | 5.50 / 16.50 | | | The **backend's current default** (`SDC_BEDROCK_MODEL_ID`) |
| Amazon Nova Micro / Lite / Pro | 0.035 / 0.06 / 0.80 | 0.14 / 0.24 / 3.20 | | | Sensitivity: the Nova line |

**Why Regional, not Global.** Every Claude model on Bedrock has two prices. Global inference can route a
request to any AWS region worldwide, and costs about 10% less. Regional keeps inference within the US
geography. Constraint **C4** says data stays in the approved region, so the base case uses **Regional**.
Even Regional (`us.` inference profiles) spans several US regions, so whether that satisfies "the
approved region" is an open question for compliance and information security. Nova models also run
on-demand **in a single region**.

### Other prices (M: Price List API, unless marked)

| Item | Price | Marker |
|---|---|---|
| Knowledge base retrieval (AgentCore Knowledge-Base, consumption-based) | $0.001 per query, plus storage $5 per GB-month | M |
| Vector store: OpenSearch Serverless | $0.24 per OCU-hour × **2 OCUs minimum** (1 indexing + 1 search, redundancy off) = **$350.40 a month** | M (price) · A (minimum: confirm in the calculator) |
| Bedrock Guardrails, text | Content filter $0.15, denied topics $0.15, PII filter $0.10 and contextual grounding $0.10 per 1K text units, so **~$0.0006 per text unit** with all four on | M (price) · A (1 unit ≈ 1,000 characters) |
| Embeddings, Titan Text v2 | $0.00002 per 1K tokens, which is negligible for 40 SOPs and per-query embedding | M |
| Step Functions, Standard | $0.025 per 1K state transitions | A: not returned by the API query, **confirm in the calculator** |
| AgentCore Runtime (option C) | $0.0895 per vCPU-hour and $0.00945 per GB-hour, consumption-based | M |
| Platform floor: Lambda, API Gateway, CloudWatch logs | $100 a month | A |

### Tokens (M: CountTokens on 30 tickets, 5 per break type)

| Item | Tokens | Marker | Note |
|---|---|---|---|
| Classify prompt, as `converse_json` builds it (system, break record JSON, `TriageResult` schema) | **450** mean (433–477) | **M** | Day 4's teaching number was 1,500, so the real prompt is 3× smaller |
| Of which the static prefix (system and schema) | 359 | **M** | **Too short to cache.** It is below the minimum cacheable prefix, which is 512–4,096 tokens depending on the model |
| Propose and draft context, without SOP text (system, break, trade, masked SSI) | **600** mean (max 646) | **M** | Built from real records in the data pack |
| Retrieved SOP text | 1,500 (3 chunks × 500) | A | Only 2 short SOPs exist today. Re-measure when the 40-SOP pack arrives |
| Tokenizer uplift for Claude 5.x | × 1.35 | A | CountTokens doesn't support the Claude 5.5 models yet. The counts above use the Sonnet 4.5 tokenizer, and newer tokenizers use up to ~1.35× as many. Conservative |
| Output: classify / extract / propose and draft / Q&A answer / agent-loop call | 120 / 150 / 650 / 300 / 200 | A | Read from `usage.outputTokens` once the Bedrock spike runs |

---

## 2. Steps: tokens in and out per break, base models

| Option | Step | Model | In | Out | Calls per break | Source of the share |
|---|---|---|---|---|---|---|
| **A** | Answer a question, cited | Sonnet 5.5 | 200 + 1,500 SOP | 300 | 2.4 (3 questions on 80% of breaks) | A (Day 4 demo) |
| **B** | Classify (JSON) | Haiku 5.5 | 450 | 120 | 1.05 (5% retries on invalid JSON) | M (tokens) · A (retries) |
| **B** | Extract fields from email | Haiku 5.5 | 700 | 150 | 0.22 | **M**: 67 of 300 tickets are email-sourced |
| **B** | Propose a resolution and draft the message (one call) | Sonnet 5.5 | 600 + 1,500 SOP | 650 | 0.90 (low-confidence cases escalate first) | A |
| **C** | Agent loop (plan, tools, retrieve, propose, draft) | Sonnet 5.5 | 2,100 rising by +400 per call (2,100 → 4,100) | 200 each | 6 | A: count real calls when C is spiked |

All Claude counts are multiplied by 1.35 for the newer tokenizer.

---

## 3. Results

### Variable cost per break (base: Haiku 5.5 + Sonnet 5.5, Regional)

| Line | A. Knowledge-base copilot | B. Deterministic workflow | C. Agent with approval gate |
|---|---|---|---|
| Model calls | $0.0228 | $0.0145 (classify $0.0002 · extract $0.00005 · propose and draft **$0.0143**) | $0.0731 (6 loop calls) |
| Knowledge base retrieval | $0.0024 | $0.0009 | $0.0015 |
| Guardrails | $0.0029 | $0.0012 | $0.0018 |
| Step Functions / AgentCore Runtime | — | $0.0003 | $0.0009 |
| **Variable cost per break** | **$0.0281 (₹2.39)** | **$0.0169 (₹1.44)** | **$0.0773 (₹6.57)** |

**What drives B's cost:** the one Sonnet call that proposes and drafts is **85% of B's variable cost**.
Classify on Haiku costs almost nothing, at $0.00016 per break.

### Fixed cost per month (all options)

| Line | Per month |
|---|---|
| Vector store, OpenSearch Serverless (2 OCUs) | $350.40 |
| Platform floor: Lambda, API Gateway, logs (A) | $100.00 |
| **Fixed per month** | **$450** |

### Compare: per month, per year, per break all-in

| Volume | A | B | C |
|---|---|---|---|
| **Pilot team, 135 a day** | $534 a month · ₹0.54M a year · $0.18 per break | **$501 a month · ₹0.51M a year · $0.17 per break** | $680 a month · ₹0.69M a year · $0.23 per break |
| **Pilot slice desk-wide, 540 a day** | $784 · ₹0.80M · $0.066 | **$651 · ₹0.66M · $0.055 (₹4.66)** | $1,368 · ₹1.40M · $0.115 |
| **Whole desk, 1,200 a day** (Day 4 basis) | $1,192 · ₹1.22M · $0.045 | **$897 · ₹0.91M · $0.034** | $2,490 · ₹2.54M · $0.094 |
| Drafts messages? | No | Yes, with approval | Yes, with approval |

**Readings:**
- **At pilot volume, fixed costs dominate.** For B, $450 of ~$500 a month is the vector-store floor and the
  platform. The per-break figure only looks high because there are few breaks.
- **B is the cheapest to run at every volume.** It costs less than A, which answers ~2.4 questions per
  break on the large model but drafts nothing, and about half as much as C.
- **Run cost is small next to analyst time.** B costs **₹4.66 per break all-in** desk-wide, against
  **₹264 per break** of analyst time today. That is why cost carries a weight of 15, not more, in the
  options matrix.

---

## 4. Sensitivity: one input at a time (option B, variable cost per break)

| Change from base | B per break | Change |
|---|---|---|
| **Base** | $0.0169 (₹1.44) | — |
| Nova line (Nova Micro classify, Nova Pro draft) | $0.0058 (₹0.50) | **−66%**, if Nova Pro's drafts pass the golden set (SC-07) |
| Nova Lite for classify, Sonnet 5.5 for drafting | $0.0168 | −1%: classify is already negligible |
| **Backend's default today (Haiku 4.5 + Sonnet 4.5)** | $0.0199 | **+17%**: the older models cost more |
| Global endpoints instead of Regional | $0.0156 | −8%, **not allowed under C4** |
| Tokenizer uplift 1.0 instead of 1.35 | $0.0131 | −22% |
| **Retrieved SOP text doubles (3,000 tokens)** | $0.0209 | **+24%** |
| Sonnet 5.5 for classify as well | $0.0209 | +24%: Day 4 says to start small |
| **Swap the vector store for the consumption-based knowledge base** | Monthly at 540 a day: **$301 instead of $651** | **−54% of the monthly bill** at pilot-slice volume, if it fits the design |
| Twice the volume (1,080 a day) | Monthly $852 | +31%, because the fixed floor is shared |
| **Option C with prompt caching on the loop** | C: $0.0394 instead of $0.0773 | **−49% for C**. It is still 2.3× B |

**What moves the answer most:**
1. **The fixed vector-store floor** at pilot volume. Choose the knowledge-base storage first (2.3).
2. **Model choice for the drafting step,** whether Sonnet 5.5 or Nova Pro. Test both on the golden set
   (SC-07) before choosing on price.
3. **How much SOP text is retrieved.** Tune the chunk count in retrieval tuning (Sprint 4).

**Batch inference** (Day 4) is about 50% cheaper. It fits nightly re-scoring and the golden-set eval runs,
not live breaks, where an analyst is waiting.

---

## 5. Pricing Calculator entry sheet (one estimate per option)

Create **one estimate per option** at <https://calculator.aws>, in region **US East (N. Virginia)**. Enter
these monthly quantities for the **pilot slice desk-wide (540 a day × 22 days)**, then paste each saved
link into the table below.

| Calculator line | A | B | C |
|---|---|---|---|
| Bedrock: Claude Haiku 5.5 (Regional), input / output tokens | — | 10.05M / 2.55M | — |
| Bedrock: Claude Sonnet 5.5 (Regional), input / output tokens | 65.44M / 11.55M | 30.31M / 9.38M | 298.31M / 19.25M (or with caching: see §4) |
| Knowledge base retrieval queries | 28,512 | 10,692 | 17,820 |
| Bedrock Guardrails text units | 57,024 | 23,760 | 35,640 |
| OpenSearch Serverless OCUs | 2 (1 indexing + 1 search) | 2 | 2 |
| Step Functions Standard state transitions | — | 142,560 | — |
| AgentCore Runtime vCPU-hours / GB-hours | — | — | 99 / 198 |
| Lambda, API Gateway, CloudWatch logs | Enter the actuals (placeholder $100) | same | same |
| **Model-token subtotal (this sheet)** | **$271** | **$172** | **$868** |
| **Saved estimate link** | *to add* | *to add* | *to add* |

For the whole-desk figures (1,200 a day), multiply the token and query lines by 2.22.

---

## 6. Open items: not yet measured

| Open item | Owner | Changes |
|---|---|---|
| **Is a `us.` (US-geography) inference profile acceptable under C4, or must inference stay in one region?** If one region only, the choice narrows to in-region on-demand models, which affects both price and model choice | Compliance and information security | Model choice, price |
| Real output tokens per step. Read `usage.outputTokens` in the Bedrock spike ([spike log](spike-log.md), Run 2) | Me (Builder) | All per-break figures |
| The Claude 5.5 tokenizer factor. Measure with `usage.inputTokens` on the same 30 prompts | Me | Uplift (base 1.35) |
| Real SOP chunk sizes when the 40-SOP pack arrives | Me (2.3) | SOP tokens (base 1,500) |
| Minimum OCUs, and whether the consumption-based knowledge base fits Bedrock Knowledge Bases (2.3) | Me (Architect) | Fixed floor (the biggest line at pilot volume) |
| Step Functions price and the platform floor, from the calculator | Me (Platform) | Small lines |
| Option C's real calls per break (base guess: 6) | Me, if C is spiked | C's cost (score 1) |
| The backend's default model (`SDC_BEDROCK_MODEL_ID` = Sonnet 4.5) is **17% more expensive** than Sonnet 5.5. Decide the drafting model on golden-set quality, then set the config | Me (2.1 / 2.6) | Run cost |

**Guardrails on spend (Day 4):** a budget and alarm in the sandbox account, a tag on every resource
(`project=sdc`), tokens logged per call (`converse` already logs them), a loop cap (`SDC_MAX_AGENT_STEPS`),
an output cap (`maxTokens`), and a weekly review of cost per break.
