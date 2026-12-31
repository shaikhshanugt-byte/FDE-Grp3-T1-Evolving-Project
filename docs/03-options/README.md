# 03-options: solution options (Sprint 1)

> **Synthetic data.** Shares and evidence come from the project brief and the
> [discovery interview notes](../01-discovery/README.md).

**What this folder holds:**
1. [Solution spectrum scan](solution-spectrum-scan.md): the Solution Architect deliverable. It covers every rung, every component (build or buy), and the agent test. Feeds increment 1.8.
2. [Break types on the solution spectrum](#day-4-try-it-1-place-the-six-break-types): Day 4, Try it 1.
3. [Options trade-off matrix](options-matrix.md) (1.8): locked weights, 15 scored cells with evidence, weighted totals, 7 weight sets and the floor screen.
4. [Spike log](spike-log.md): keyword-rule baseline run on 10 and on 300 tickets. The Bedrock classify run is ready.
5. [Recommendation](recommendation.md): **option B, the deterministic workflow with named-analyst approval**, and when we would choose differently.

6. [Token and cost model](cost-model.md) (1.7): real AWS list prices, measured prompt tokens, three options costed, sensitivity, and the Pricing Calculator entry sheet. Rerun with `backend/scripts/cost_model.py`. The options are re-costed on Bedrock Knowledge Bases, Flows and Agents, with reasoning and caching tokens, in [Cost model by Bedrock service](#cost-model-by-bedrock-service-a-knowledge-bases--b-flows--c-agents) below.
7. [Weight matrix: four stakeholder weight sets](#weight-matrix-four-stakeholder-weight-sets-day-5-labs-1-and-4) and the [recommendation across the five Day 5 criteria](#recommendation-across-the-five-day-5-criteria) (fit, cost, feasibility, adoption, security), scored on the Bedrock designs.

---

## Day 4 Try it 1: place the six break types

**Task:** for each of the six break types, choose the lowest rung on the solution spectrum that could
handle it, and give a one-line reason.

**Done when:**
- Every break type has a rung and a reason.
- At least one break type is placed lower than I first thought.

Worked solo, using all five role lenses.

### The five rungs (Day 4 deck)

| Rung | Name | Example | Move right only if… |
|---|---|---|---|
| 1 | SaaS copilot | A bought, configured assistant | — |
| 2 | Managed AWS | Bedrock Knowledge Bases, Bedrock Agents | Rung 1 can't meet the criteria |
| 3 | Workflow | Step Functions, Bedrock Flows. A fixed path, where a model does one job per step **or none** | Rung 2 can't meet the criteria |
| 4 | Agent framework | LangGraph on AgentCore. The model picks the next step and calls tools | Rung 3 can't meet the criteria |
| 5 | Custom build | Your own services and code | Used alongside the rungs to its left, not instead of them |

A plain rule or alert is a rung 3 workflow step with **no model call**. It is the cheapest and most
auditable choice wherever the inputs are structured.

### Placement

The steps from the deck:
1. List the six break types with their share of breaks.
2. Mark the input: structured fields or free text?
3. Mark the path: fixed steps or a search?
4. Choose the lowest rung that could work.
5. Write one line of reasoning for each.
6. Pick the placement I'm least sure of.

| Break type | Share (S) | Input | Path | My first thought | **Lowest rung that could work** | One-line reason | In pilot? |
|---|---|---|---|---|---|---|---|
| SSI mismatch | 28% | Structured SSI fields, plus a free-text counterparty email | Fixed: look up, compare, cite the SOP, draft, approve | Rung 4 agent | **Rung 3: workflow with one model step to draft, plus analyst approval** ⬇ | Comparing the SSI on file with the counterparty's is a rule, and the steps can be drawn in advance. The model is needed only to write the message. | Yes |
| Missing or wrong allocation | 20% | Structured: block trade and allocation file | Fixed | Rung 3 workflow with a model step | **Rung 3: rule only, no model** ⬇ | The ops lead called it "pure maths". A deterministic split check is cheaper, exact and auditable. | No (separate rule fix) |
| Price or quantity mismatch | 17% | Structured: booked trade against confirmation values | Fixed: compare, then explain | Rung 4 agent | **Rung 3: rule compares, model explains and drafts** ⬇ | Finding the difference is arithmetic. The model only explains it to the analyst and drafts the query. | Yes |
| Unmatched confirmation | 15% | Structured: affirmation status and age | Fixed: a chase on a schedule | Rung 3 workflow | **Rung 3: scheduled chase with a template message, model optional** | It is repetitive follow-up. A timer and a template cover most of it, and a model is needed only for unusual replies. | No (later slice) |
| Insufficient securities | 11% | Structured: positions and settlement date | Fixed alert, then a human decision | Rung 3 workflow | **Rung 3: deterministic alert, a person decides** | Funding and borrowing are human decisions (sponsor and brief). The system's job is to warn early, not to decide. | No |
| Corporate-action impact | 9% | Free text: notices, terms, entitlement rules | A search: read, interpret, then decide what applies | Rung 4 agent | **Rung 2: managed knowledge base answering with citations (assistive)** ⬇ | Start by helping the analyst read notices and SOPs with cited answers. Move to an agent only if answer-only can't meet the criteria. | No (later slice) |

⬇ marks a placement lower than my first thought. That is 4 of 6, which meets the "at least one" done-when
check.

### Least sure: corporate-action impact

- **Why I'm unsure:** working out a changed entitlement means reading a notice, matching it to positions
  on pending trades and doing a calculation. Answer-only (rung 2) may help the analyst read, but not
  shorten the work enough.
- **What would move it right:** if a cited-answer trial on corporate-action cases doesn't move minutes
  per break (SC-01), the next step is rung 3 (a workflow with an extraction step), then rung 4 (an agent).
- **The runner-up for least sure is SSI mismatch.** Counterparty emails are free-form and often carry
  forwarded threads or pasted instructions. If the draft step can't cope with messy replies, a rung 4
  agent with approval may earn its place. That is exactly what option C has to prove on Day 5.

### What this means for the options (input to Day 5)

| Option | Rung | What the placement says |
|---|---|---|
| A. Knowledge-base copilot | 2 | Fits corporate actions as a first step. For the pilot types it removes SOP searching, but not record checks or drafting. |
| B. Deterministic workflow | 3 | **Covers 5 of the 6 types at their lowest rung**, including both pilot types (SSI and price or quantity mismatch, 45%). This is the option I lean towards, and it is what the [to-be process map](../02-value/README.md#process-maps-increment-16) shows. |
| C. Agent with approval | 4 | No break type *needs* rung 4 at its lowest placement. C must justify its extra cost and control burden on messy counterparty emails and on corporate actions. |

Whatever the rung, two things hold for every option: **unapproved writes = 0** (SC-10), and Settlement
Core is reached only by an approved batch file.

---

## Cost model by Bedrock service (A: Knowledge Bases · B: Flows · C: Agents)

> **Why this section exists.** The [token and cost model](cost-model.md) (1.7) costs option B on
> **Step Functions** and option C on **LangGraph with AgentCore Runtime**. This section re-costs the three
> options on the services the team chose: **Bedrock Knowledge Bases (A), Bedrock Flows (B) and Bedrock
> Agents (C)**. It also adds **reasoning tokens** and **prompt caching** where they matter. It reuses the
> 1.7 inputs (measured token counts, model prices, tokenizer uplift, volumes and fixed costs), so the two
> models can be compared line by line. The [cost model](cost-model.md) itself is unchanged.

Markers: **M** is measured (AWS Price List API, us-east-1, pulled 2026-12-31, or CountTokens in 1.7), and **A** is assumed.

### Assumptions

**Reused from 1.7:**
- **Volumes:** 135, 540 and 1,200 breaks a day, over 22 business days a month, at ₹85 to the dollar.
- **Models:** Claude Haiku 5.5 and Sonnet 5.5, at **Regional** prices (constraint C4).
- **Tokenizer:** a × 1.35 uplift on all Claude token counts.
- **Fixed monthly cost:** OpenSearch Serverless at 2 OCUs ($350.40) plus a platform floor ($100), so **$450.40 a month**.

**Prices (USD):**

| Item | Price | Marker | Used by |
|---|---|---|---|
| Claude Haiku 5.5, Regional: input / output / cache read / cache write per 1M tokens | 0.11 / 0.55 / 0.011 / 0.1375 | M (1.7) | B |
| Claude Sonnet 5.5, Regional: input / output / cache read / cache write per 1M tokens | 2.20 / 11.00 / 0.11 / 2.75 | M (1.7) | A, B, C |
| **Reasoning (extended thinking) tokens** | **Billed as output tokens**, at $11.00 per 1M on Sonnet 5.5 | Claude billing rule | B (sensitivity), C |
| **Bedrock Flows** | **$0.035 per 1K node transitions** (`BedrockFlows-invokeFlow`) | **M** | B |
| **Bedrock Agents** | **No separate orchestration charge.** You pay for the model tokens, the knowledge base, Guardrails and the action-group Lambdas. The Price List has no Agents line | M (no line) · confirm in the calculator | C |
| **Bedrock Knowledge Bases**, retrieval on your own vector store | **No per-query fee.** The cost is query embedding plus the vector store. Only GenerateQuery (SQL over structured data) is billed, at $2 per 1K, and it isn't used here | M | A, B, C |
| Query embedding, Titan Text v2 | $0.00002 per 1K tokens, at ~50 tokens a query | M (1.7) · A | A, B, C |
| Bedrock Guardrails, text (4 policies) | ~$0.0006 per text unit | M (1.7) | A, B, C |
| Lambda, ARM | $0.20 per 1M requests and $0.0000133334 per GB-second. At 512 MB × 200 ms that is ~$0.0000015 a call | M · A (size and duration) | B (3 a break), C (4 a break) |
| OpenSearch Serverless (the knowledge base vector store) | 2 OCUs × $0.24 × 730 h = $350.40 a month | M (1.7) | Fixed, all options |
| Platform floor: API Gateway, CloudWatch, S3 | $100 a month | A (1.7) | Fixed, all options |

> Bedrock Knowledge Bases bills nothing per query. That makes A's and B's retrieval slightly cheaper here
> than in 1.7, which used the consumption-based AgentCore price of $0.001 per query.

### Steps and tokens per break (before the × 1.35 uplift)

| Option | Bedrock service | Step | Model | Input | Output | Reasoning | Cache | Calls a break |
|---|---|---|---|---|---|---|---|---|
| **A** | Knowledge Bases: `RetrieveAndGenerate` | Answer an analyst question, with citations | Sonnet 5.5 | 200 + 1,500 SOP chunks | 300 | **None.** Cited Q&A doesn't need it | **None.** The prompt changes with every retrieval, and the static part (~200) is below the minimum cacheable prefix | 2.4 (3 questions on 80% of breaks) |
| **B** | Flows: prompt node | Classify (JSON) | Haiku 5.5 | 450 (M) | 120 | None | **None.** The static prefix is 359 tokens (M), below the cache minimum | 1.05 (5% retries) |
| **B** | Flows: condition, then prompt node | Extract fields from an email | Haiku 5.5 | 700 | 150 | None | None | 0.22 (email share, M) |
| **B** | Flows: KB node, then prompt node | Propose a resolution and draft the message | Sonnet 5.5 | 600 (M) + 1,500 SOP | 650 | **None in the base case.** The rule nodes do the reasoning. See the sensitivity table | None. The retrieved SOP text changes each time | 0.90 |
| **B** | Flows: input, 3 Lambda nodes (trade, SSI, rule compare), conditions, output | Orchestration | — | — | — | — | — | **12 node transitions** (A) |
| **C** | Agents: orchestration loop | Plan, call tools, retrieve, propose, draft | Sonnet 5.5 | **2,000 static** (agent orchestration template, instructions, 4 action-group schemas, KB description) + 2,100 context, growing by 400 a call | 200 | **400 a call** (thinking on for planning) | **Base: none.** With caching on, the 2,000-token static prefix is written on call 1 and read on calls 2–6 | **6 orchestration calls** (A), 4 Lambda tool calls |

### Variable cost per break, at Regional prices

| Line | A. Knowledge Bases | B. Flows | C. Agents | C. Agents, with caching |
|---|---|---|---|---|
| Model tokens (input + output + reasoning) | $0.0228 | $0.0145 (draft **$0.0143**) | $0.1443 | $0.1176 |
| of which **reasoning tokens** | — | — | **$0.0356** (24% of C) | $0.0356 |
| of which **cache** (writes + reads) | — | — | — | write $0.0074 + read $0.0015, saving **$0.027** |
| Knowledge base: query embedding | ~$0.000002 | ~$0.000001 | ~$0.000002 | ~$0.000002 |
| Guardrails | $0.0029 | $0.0012 | $0.0018 | $0.0018 |
| **Bedrock Flows node transitions** | — | **$0.0004** | — | — |
| Lambda (lookups and tools) | — | $0.000005 | $0.000006 | $0.000006 |
| **Variable cost per break** | **$0.0257 (₹2.18)** | **$0.0161 (₹1.37)** | **$0.1461 (₹12.42)** | **$0.1194 (₹10.15)** |

**Per-call cost of the C agent loop** (input grows as the tool results build up): $0.021, then $0.022, $0.023,
$0.025, $0.026 and $0.027. That totals $0.144 of tokens. With caching, call 1 costs more ($0.023, for the cache write) and
calls 2–6 cost $0.017 to $0.021.

### Monthly and yearly cost, including the $450 fixed floor

| Volume | A. Knowledge Bases | **B. Flows** | C. Agents | C. Agents, with caching |
|---|---|---|---|---|
| Pilot team, 135 a day | $527 a month · ₹0.54M a year · $0.177 a break | **$498 · ₹0.51M · $0.168** | $884 · ₹0.90M · $0.298 | $805 · ₹0.82M · $0.271 |
| Pilot slice desk-wide, 540 a day | $756 · ₹0.77M · $0.064 | **$642 · ₹0.65M · $0.054 (₹4.59)** | $2,187 · ₹2.23M · $0.184 | $1,869 · ₹1.91M · $0.157 |
| Whole desk, 1,200 a day | $1,129 · ₹1.15M · $0.043 | **$876 · ₹0.89M · $0.033** | $4,309 · ₹4.39M · $0.163 | $3,603 · ₹3.68M · $0.137 |

**Monthly volumes at 540 a day, for the Pricing Calculator:**

| Option | Volumes |
|---|---|
| **A** | Sonnet: 65.4M input and 11.5M output tokens. Guardrails: 57,024 text units |
| **B** | Haiku: 10.0M input and 2.6M output tokens. Sonnet: 30.3M input and 9.4M output tokens. Flows: 142,560 node transitions. Lambda: 35,640 requests. Guardrails: 23,760 text units |
| **C** | Sonnet: 490.8M input and 57.7M output tokens, of which 38.5M are reasoning. Lambda: 47,520 requests. Guardrails: 35,640 text units |
| **C, with caching** | Sonnet: 298.3M fresh input, 32.1M cache-write and 160.4M cache-read tokens |

### Sensitivity: one change at a time

| Change | Variable cost a break | Monthly at 540 a day |
|---|---|---|
| **B base** | $0.0161 | $642 |
| B with reasoning on the draft step (600 thinking tokens) | $0.0242 (**+50%**) | $737 |
| **C base** (6 calls, 400 reasoning tokens a call) | $0.1461 | $2,187 |
| C with reasoning off | $0.1105 (−24%) | $1,763 |
| C at the minimum thinking budget, if all 1,024 tokens are used | $0.2017 (+38%) | $2,847 |
| C at 10 orchestration calls a break, not 6 | $0.2661 (**+82%**) | $3,612 |
| C with a 3,500-token orchestration template, not 2,000 | $0.1729 (+18%) | $2,504 |
| C with prompt caching on the static prefix | $0.1194 (−18%) | $1,869 |

### What this shows

1. **B on Bedrock Flows is still the cheapest at every volume.** Flows orchestration costs **$0.0004 a
   break** ($60 a month at 540 a day). The single Sonnet propose-and-draft call is **89% of B's variable cost**.
2. **C on Bedrock Agents costs about 9× B per break, and about 2× what 1.7 estimated for C.** A managed
   agent sends its orchestration template and tool schemas with **every** call. It also re-reads a growing
   context and, with thinking on, pays for reasoning at output-token prices. The two biggest unknowns
   are the **number of orchestration calls** and the **reasoning budget**. Both should be measured in a spike
   using the agent trace (`usage` per step) before C is scored again.
3. **Caching only matters for C.** A's and B's static prompts are below the cache minimum, and their retrieved
   content changes on every call. For C, caching the static prefix saves **18%**. Bedrock Agents caching support
   for Sonnet 5.5 is **unconfirmed (A)** and needs checking.
4. **Reasoning is a choice we make step by step.** It's off for A and B in the base case, because rules and
   the knowledge base supply the logic. For B, turn thinking on for the draft step only if it improves
   golden-set quality (SC-07). It would add about 50% to B's variable cost, or about $95 a month at 540 a day.
5. **At pilot volume, the fixed floor dominates A and B.** The $450 a month floor is 60–90% of their bills, so
   the vector-store decision (OpenSearch Serverless versus a cheaper store) moves the total more than the model choice does.
6. **This doesn't change the recommendation.** It strengthens the case for [option B](recommendation.md). Run
   cost stays small next to analyst time (₹4.59 a break all-in for B against ₹264 a break today).

**Open items for this section:**
- Confirm in the Pricing Calculator that Bedrock Agents has no separate charge.
- Confirm Bedrock Agents prompt-caching support for Sonnet 5.5.
- Measure C's calls a break and reasoning tokens in a spike.
- Count the Flows node transitions on the built flow.

---

## Weight matrix: four stakeholder weight sets (Day 5, Labs 1 and 4)

> **Why this section exists.** The [options matrix](options-matrix.md) (1.8) uses one locked set of weights,
> and tests other sets that are named by criterion ("fit-heavy", "cost-heavy"). This section adds **one
> set of weights for each stakeholder**, built from what each of them said in
> [discovery](../01-discovery/README.md), and scores the options **as designed on Bedrock**
> (A: Knowledge Bases, B: Flows, C: Agents), using the [Bedrock cost model above](#cost-model-by-bedrock-service-a-knowledge-bases--b-flows--c-agents).
> The Day 5 rules apply. Weights come from the client, not from us, and are locked before scoring.
> If the leader changes, we say so.

### Step 1: each stakeholder's weights (fit / cost / feasibility / adoption / security, out of 100)

| # | Stakeholder | Fit | Cost | Feas. | Adopt. | Sec. | Why (their words) | Marker |
|---|---|---|---|---|---|---|---|---|
| W1 | **Head of Settlement Operations (sponsor)** | **40** | 20 | 10 | 10 | 20 | "Halves the time per break and cuts our fails" is why she is funding the pilot, so fit dominates. "Lower cost per break" is an outcome she named, and she sets the budget after seeing the cost model. "No new operational risk" is her guardrail. She is less concerned with how it is built | S (interview 1) |
| W2 | **Ops team lead** | 30 | 5 | 15 | **35** | 15 | His tests are about use: "drafts an email I'd actually send", "not longer checking its work than doing it", "my analysts know what they are doing". He fears a headcount play. Run cost isn't his concern | S (interview 2) |
| W3 | **Compliance officer** | 20 | 5 | 10 | 20 | **45** | She is the gatekeeper: "every message approved by a named person", "zero unapproved messages", "see the whole trail". "Being right is not the same as being compliant." Adoption matters to her only because people who bypass the tool cause breaches | S (interview 3) |
| W4 | **Information security and enterprise architect** | 15 | 10 | **25** | 10 | **40** | SSI data is CONFIDENTIAL, C4 keeps data in the approved region, and only approved platform services may be used. Settlement Core has no API. Feasibility here means "can we run and support it on approved services" | **A**: interview still to come. Confirm when it happens |
| **W0** | **Blended: the mean of W1–W4, rounded** | **25** | **10** | **15** | **20** | **30** | **The set we lock.** No single stakeholder wins; security and fit lead, as in every interview | Derived |

For reference: the Day 5 deck example is 30 / 20 / 20 / 15 / 15, and the 1.8 locked set is 30 / 15 / 15 / 15 / 25.

### Step 2: scores for the Bedrock designs (1–5, Day 5 anchors)

The scores match the [1.8 matrix](options-matrix.md#3-the-matrix). This table only adds what changes when each
option is built on its Bedrock service. **(G)** marks a guess.

| Criterion | A. Bedrock Knowledge Bases | B. Bedrock Flows | C. Bedrock Agents |
|---|---|---|---|
| **Fit** | **2.** Cited SOP answers remove only the SOP search (~5 min). The best case for SC-01 is ~17 min, which **misses the 16-minute floor** | **4.** Prompt nodes (classify, extract, draft), Lambda nodes (trade and SSI lookups, rule compare) and a KB node (SOP) cover P1–P4. SC-01 is 14.2 min at 60% coverage. Coverage on messy emails is unproven | **4 (G).** The same help as B, and possibly higher coverage on messy emails and multi-issue breaks. Not yet spiked |
| **Cost** | **5.** Lowest year-1 total: ₹4.0M build (A) + ₹0.77M a year to run at 540 a day | **3.** ₹10.0M build (A) + **₹0.65M a year, the lowest run cost** ($0.054 a break all-in). Flows itself adds $0.0004 a break | **1.** ₹14.0M build (A) + ₹2.23M a year (₹1.91M with caching). **9× B's run cost per break**, because the orchestration template is resent on every call and reasoning tokens are billed at output prices |
| **Feasibility** | **5.** Fully managed: S3, Bedrock Knowledge Bases and OpenSearch Serverless. Little code | **4.** Flows is managed and visual, and the Lambda lookups are small. But Flows has no built-in pause for a person, so **approval sits outside the flow** (the flow writes a draft, the analyst approves in the UI, then an "act" Lambda writes the batch file). The audit trail and the batch-file adapter are custom | **3.** Agents is managed, and action groups can require user confirmation. But the orchestration prompt is hard to tune and debug, it needs trajectory evals (4.2) and injection red-teaming (3.8), and the number of calls per break is unknown |
| **Adoption** | **3.** Low friction, but it doesn't "fill in the trade and SSI" or draft the email the ops lead asked for | **4.** Every break follows the same path, which matches how the ops lead described the work. The analyst approves, edits or rejects every draft. Risk: weak drafts make review longer | **3.** Behaviour varies from one break to the next. "If it can't show its working, it doesn't go live" (compliance). "I don't want a robot second-guessing them" (ops lead) |
| **Security** | **5.** It reads SOPs only: no SSIs, no tools, no writes. Guardrails grounding handles outdated SOPs | **4.** Masked, read-only Lambda lookups (SC-11). The path is fixed in the flow definition, so injected email text can only change the *draft*, never which nodes run. Guardrails run on prompt nodes. A named analyst approves | **2.** The model chooses which action group to call, so injected email text can steer tool choice (12 adversarial tickets in the pack). Confirmation on the write action is required but isn't enough on its own |

### Step 3: weighted totals under each weight set

Weighted total = Σ (score × weight) / 100. Scores (fit, cost, feasibility, adoption, security): A = 2,5,5,3,5 · B = 4,3,4,4,4 · C = 4,1,3,3,2.

| Weight set | A. Knowledge Bases | B. Flows | C. Agents | Leader | Margin |
|---|---|---|---|---|---|
| **W0 Blended, locked: 25 / 10 / 15 / 20 / 30** | 3.85 | **3.90** | 2.75 | **B, narrowly** | 0.05 |
| W1 Sponsor: 40 / 20 / 10 / 10 / 20 | 3.60 | **3.80** | 2.80 | **B** | 0.20 |
| W2 Ops team lead: 30 / 5 / 15 / 35 / 15 | 3.40 | **3.95** | 3.05 | **B** | 0.55 |
| W3 Compliance: 20 / 5 / 10 / 20 / 45 | **4.00** | 3.95 | 2.65 | A and B tied | 0.05 |
| W4 Information security and EA (A): 15 / 10 / 25 / 10 / 40 | **4.35** | 3.90 | 2.55 | **A** | 0.45 |
| Day 5 example: 30 / 20 / 20 / 15 / 15 | 3.80 | 3.80 | 2.75 | A and B tied | 0.00 |

**What the totals say, honestly:**
- **C never leads under any stakeholder's weights.** Its best result is 3.05 (the ops lead), still 0.9 behind B.
- **The two business owners, the sponsor and the ops lead, both put B first.** The **control owners**
  (compliance, and information security once interviewed) put A level with or ahead of B. **The leader changes**,
  and under the Day 5 rule the recommendation has to say so.
- **Under the locked blended weights, A and B are tied** (0.05 apart). Day 5 quizzes 3 and 4 say not to pick on the
  total, but to find the evidence that separates them.

### Step 4: what separates A and B (the floor screen, agreed on Day 2 before scoring)

| Screen | A. Knowledge Bases | B. Flows | C. Agents |
|---|---|---|---|
| SC-01: net minutes per break can reach the floor of **≤ 16** | ❌ ~17 min at best | ✅ 14.2 min (plan A), 10.75 min (plan B) | ✅ ≤ 14.2 min (G) |
| SC-10: unapproved messages or writes = 0 | ✅ No actions | ✅ Approval sits outside the flow; only the act Lambda can write | ⚠️ Only if confirmation is enforced on every write action |
| SC-11: no account numbers in logs or traces | ✅ SSIs never touched | ✅ Lookups mask the data before it reaches a prompt node | ⚠️ Agent traces contain tool results, so masking must happen inside every action group |

**A is safest and cheapest, but it cannot deliver the outcome the sponsor is buying.** B is the only option that passes every screen.

---

## Recommendation across the five Day 5 criteria

### Verdict on each criterion

| Criterion | Best | Verdict |
|---|---|---|
| **Fit** | **B** (tied with C, but C's score is a guess) | Only B and C reach the SC-01 floor. B gets there by a fixed path whose behaviour we can predict |
| **Cost** | **A** on year-1 total, **B** on run cost | A is cheapest to build. B is cheapest per break at every volume ($0.054 all-in at 540 a day). C is the most expensive on both. Run cost is small next to analyst time (₹264 a break), so cost doesn't decide this |
| **Feasibility** | **A**, then B | A is fully managed. B is managed, plus a small custom layer (approval UI, audit, batch file) that **every** option that drafts or acts would need. C adds evals and red-teaming we haven't budgeted |
| **Adoption** | **B** | It does the work the ops lead described, step by step, and keeps the analyst in charge |
| **Security** | **A**, then B | A has the least exposure because it touches no SSIs. B keeps injection confined to a draft a person reviews. C's tool choice is open to injection |

**B is first or second on all five criteria and last on none.** A wins three criteria but fails the primary metric's floor. C wins none.

### Recommendation statement (Day 5 template)

```
PREFERRED   B. Deterministic workflow on Amazon Bedrock Flows, with named-analyst approval.
            Weighted total 3.90 on the blended stakeholder weights (25/10/15/20/30),
            against A at 3.85 and C at 2.75. A and B are tied on the total; B is
            preferred because it is the only option that clears the Day 2 floor screen.

BECAUSE     1. FIT: it delivers what the sponsor is buying. SC-01 goes from 22 to 14.2 min
               (past the 16-min floor), and to 10.75 min at 75% coverage. A tops out at
               ~17 min. Both business owners' weights (sponsor, ops lead) rank B first.
            2. SECURITY AND ADOPTION: it is safe by construction and works the way analysts
               already work. The path is fixed in the flow definition, so injected email
               text can only change a draft that a named analyst approves (SC-10, compliance's
               hard gate). The flow follows the ops lead's own six steps.
            3. COST AND FEASIBILITY: it is the cheapest to run and is built from managed
               services. $0.016 a break variable, $642 a month all-in at 540 breaks a day,
               against $2,187 for C on Bedrock Agents. Flows, Knowledge Bases, Lambda and
               Guardrails are all managed. The only custom parts (approval UI, audit trail,
               batch-file adapter) would be needed by any option that drafts or acts.

RISKS       - Coverage on messy counterparty emails (SC-08) is unproven.
              Check: Bedrock classify and extract spike on the 67 email-sourced and
              18 edge tickets.
            - Review time could exceed 9 min if drafts are weak.
              Check: timed review in the Sprint 2 demo.
            - Compliance may not accept analyst approval as the four-eyes check.
              Check: ask the compliance officer before design freeze.
            - W4 (information security and EA) is assumed, and on those weights A leads.
              Check: hold the interview and confirm that Flows and Agents are on the approved
              list for the region.
            - Flows node transitions and Bedrock Agents pricing need confirming.
              Check: AWS Pricing Calculator.

CHOOSE A    if a PRIORITY changes: if the control owners' weights prevail (information
            security 15/10/25/10/40 gives A 4.35 against B 3.90) and the sponsor accepts
            cited SOP Q&A, not halving the time per break, as the pilot outcome.
            A is also the right first step for corporate-action breaks (9%), and the same
            knowledge base is B's SOP retrieval node, so building A isn't wasted.

CHOOSE B    (stays preferred) unless a FACT changes: if the timed sample shows SOP
            search is ≥ 6 min of effort, A could reach the SC-01 floor and the tie must
            be re-scored. If the spike shows B's in-scope coverage below the 50% floor
            (SC-08) while an agent reaches ≥ 70%, move the email-heavy breaks to C.

CHOOSE C    if a CONSTRAINT changes: if Bedrock Agents is approved by information
            security, AND red-teaming closes the injection gaps on tool choice (raising C's
            security score to ≥ 4), AND a spike shows ≤ 6 calls a break (keeping C under
            ~$0.15 a break). Then add a bounded agent for messy email threads only,
            behind B's approval step.

MATRIX      Weight sets W0–W4, scores, totals and the floor screen are in the sections above.
            The 1.8 matrix (options-matrix.md) has the full evidence for every cell.
```

### How it rolls out

| Phase | What we build | Bedrock service | Break types |
|---|---|---|---|
| **Pilot (Sprints 2–4)** | Option B: classify, look up, compare, cite, draft, then analyst approval, act and log | **Flows**, with Knowledge Bases as the SOP node, Lambda lookups and Guardrails | SSI mismatch and price or quantity mismatch (45% of breaks) |
| Alongside the pilot, cheaply | Option A as a standalone SOP Q&A for analysts, reusing B's knowledge base | **Knowledge Bases** (`RetrieveAndGenerate`) | Corporate-action impact, and general SOP questions |
| Only if the evidence asks for it | A bounded agent for messy email threads, behind B's approval step | **Agents**, with confirmation on every action group | Email-sourced breaks that B can't cover |
