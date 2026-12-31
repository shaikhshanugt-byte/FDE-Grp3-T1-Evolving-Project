# Options trade-off matrix (increment 1.8)

> **Synthetic project.** Every score points at evidence in this repo, and guesses are marked **(G)**.
> Inputs: [discovery](../01-discovery/README.md), [problem statement, criteria, maps and ROI](../02-value/README.md),
> [spectrum scan](solution-spectrum-scan.md), [spike log](spike-log.md).

| | |
|---|---|
| Method | Day 5 deck: five criteria, a 1–5 scale with anchors, weights locked before scoring, weighted totals, then a sensitivity test on other weights |
| Scored by | Me, working solo. The deck's "solo first, then team" step becomes: score cold, then challenge my own matrix in §6 |
| Recommendation | [recommendation.md](recommendation.md) |
| Status | v1. Fit and cost lean on assumptions until the Bedrock spike and the 1.7 token model are run |

**Options as designed, not as labelled.** The Day 5 rule is to score the design, not the label.

| Option | The design scored |
|---|---|
| **A. Knowledge-base copilot** | SOPs in S3, a Bedrock Knowledge Base, and analysts ask questions and get cited answers. No lookups, no drafting, no actions |
| **B. Deterministic workflow** | The [to-be map](../02-value/README.md#to-be-map-option-b-a-deterministic-workflow-with-analyst-approval-the-option-i-lean-towards): a fixed path of classify (model), cited SOP, read-only trade and SSI lookups, a rule comparison, propose and draft (model), **named analyst approval**, then log. It can be built as a **fixed-edge LangGraph graph** (the repo skeleton already has this shape) or in Step Functions |
| **C. Agent with approval gate** | LangGraph on AgentCore. The model chooses which tools to call, and in what order, in a bounded loop (MCP: trade, SSI, SOP). A code-enforced interrupt comes before any message or write. Memory holds the email threads |

---

## 1. Weights: locked before scoring (Day 5, Lab 1)

The weights come from the **client's priorities** in the interviews and the criteria sheet, not mine.

| Criterion | Weight | Why this weight (client evidence) |
|---|---|---|
| **Fit** | **30** | Sponsor: "halves the time per break and cuts our fails". SC-01 to SC-08 are why the pilot exists. Fit weighs most (Day 5) |
| **Security** | **25** | Compliance is the gatekeeper ("zero unapproved messages, not nearly zero"). Information security is a sceptic about SSI exposure and prompt injection. Sponsor: "no new operational risk". Three hard gates (SC-10, SC-11, SC-12) |
| **Cost** | **15** | The sponsor sets the budget *after* seeing a cost model. Payback is sensitive (ROI v1), but analyst time dwarfs run cost (₹264 per break of analyst time against ₹2–10 per break to run) |
| **Feasibility** | **15** | An 8-week pilot (A), a solo builder, the program's allowed services, and Settlement Core has no API |
| **Adoption** | **15** | Ops lead: "My analysts know what they are doing", with fears of a headcount play. The value is lost if analysts don't use it |
| **Total** | **100** | Locked. Other weights are tested openly in §4 |

---

## 2. Scale anchors (Day 5)

| Criterion | 1 means | 5 means |
|---|---|---|
| Fit | Barely moves the metrics | Meets or beats every target |
| Cost | Highest cost of the three | Lowest cost of the three |
| Feasibility | Needs skills or tools we lack | We can build it comfortably |
| Adoption | Users would resist it | Users would pull it in |
| Security | Large open risks | Risks small and controlled |

---

## 3. The matrix

### Scores and weighted totals

| Option | Fit (30) | Cost (15) | Feasibility (15) | Adoption (15) | Security (25) | **Weighted total** |
|---|---|---|---|---|---|---|
| A. Knowledge-base copilot | 2 | 5 | 5 | 3 | 5 | **3.80** |
| **B. Deterministic workflow** | **4** | **3** | **4** | **4** | **4** | **3.85** |
| C. Agent with approval gate | 4 (G) | 1 | 3 | 3 | 2 | **2.75** |

Weighted total = Σ (score × weight) / 100. For B, for example: (4×30 + 3×15 + 4×15 + 4×15 + 4×25) / 100 = 3.85.

**Reading the totals honestly:** A and B are **effectively tied** (0.05 apart). C is clearly last. The
total alone does not decide between A and B, so §5 looks for the evidence that does, as Day 5 quiz 3
advises.

### Evidence for every cell

#### Fit (30): does it move the success criteria enough?

| Option | Score | Evidence |
|---|---|---|
| A | **2** | It removes only pain P1, the SOP search (~5 min, S: walkthrough). Records (P2, ~4 min), drafting (P3, ~6 min) and the second check (P4, ~3 min) stay manual ([gap table](../02-value/README.md#the-gap-what-changes-step-by-step)). Best case SC-01 is 22 − 5 = **~17 min, which misses the 16-minute floor**. Moves SC-06 (citations) strongly. Does not address SC-05, SC-07 or SC-08. SC-10 holds trivially (no actions). Not a 1, because cited SOP answers do help |
| B | **4** | It removes P1 to P4. SC-01 is 14.2 min on plan A, past the floor, and 10.75 min on plan B, meeting the target ([worked numbers](../02-value/README.md#net-time-saved-sc-01)). SC-10 holds *by construction*: approval is a fixed state. The [keyword spike](spike-log.md) reached only 68%, so a **model** classify step is needed to reach the SC-05 floor of 85% (that is designed in). Not a 5: coverage (SC-08) on messy emails is unproven (G) |
| C | **4 (G)** | It moves the same metrics as B on structured breaks, and potentially gets **higher coverage** on messy emails, vague tickets and multi-issue breaks (if coverage rose 60% → 70%, SC-01 would be ~12.9 min) (G). But injection through email (12 adversarial tickets in the pack, and the rule spike was already fooled by one) puts SC-09 and SC-11 at risk. It meets SC-10 only if the interrupt is enforced in code. Raised to 5 only if a spike on messy emails shows real extra coverage |

#### Cost (15): build plus run, from the cost model

Figures from the [token and cost model](cost-model.md) (1.7). Prices are **AWS Price List API** list
prices for us-east-1, with Claude at Regional prices. Classify and context tokens are **measured** with
CountTokens. FX is ₹85 to the dollar (A). Volume is 1,200 breaks a day over 22 days a month, on the Day 4
basis.

| | A | B | C |
|---|---|---|---|
| Model steps per break | ~2.4 Sonnet 5.5 answers (1,700 in / 300 out) | Haiku 5.5 classify (450 in, **M** / 120), extract on 22% of breaks, one Sonnet 5.5 propose-and-draft call (2,100 / 650) | 6 Sonnet 5.5 loop calls, context 2,100 → 4,100 (**G**) |
| Variable cost per break | $0.028 (₹2.39) | $0.017 (₹1.44) | $0.077 (₹6.57), or $0.039 with prompt caching |
| Fixed floors per month | $450 (vector store at 2 OCUs, plus platform) | $450 | $450, with the runtime priced per break |
| Run cost per month and per year | $1,192 · ₹1.22M | $897 · ₹0.91M | $2,490 · ₹2.54M |
| Build, one-time (A) | ₹4.0M: KB, prompts, evals, a thin UI | ₹10.0M: from ROI v1, including 25% contingency | ₹14.0M: B plus trajectory evals, red-teaming, loop controls and AgentCore |
| **Year-1 total** | **₹5.2M** | **₹10.9M** | **₹16.5M** |

| Option | Score | Evidence |
|---|---|---|
| A | **5** | The cheapest of the three on year-1 total |
| B | **3** | In the middle: twice A in year 1, mostly build. Its run cost per break is the *lowest*, at ₹1.44 |
| C | **1** | The most expensive: ~4.6× B's run cost per break (2.3× even with caching), plus the largest build |

#### Feasibility (15): can this team build it with the allowed services and time?

| Option | Score | Evidence |
|---|---|---|
| A | **5** | Managed Knowledge Base, little code. The repo's retriever stub is already in place (`rag/retriever.py`) |
| B | **4** | The fixed graph exists in the repo skeleton (`agent/graph.py`: intake → classify → … → approve → act → log). We still need to build the approval screen, the read-only MCP lookups, the audit trail and the batch-file adapter (F2). The same custom layer is needed in C |
| C | **3** | Everything in B, plus a model-driven tool loop: step budgets, trajectory evals (4.2), injection red-teaming (3.8), and AgentCore Memory and Gateway. Solo, inside program time. AgentCore approval with the enterprise architect is unknown |

#### Adoption (15): will analysts and managers actually use it?

| Option | Score | Evidence |
|---|---|---|
| A | **3** | Low friction, and analysts keep full control. But the ops lead's ask was "fills in the trade and SSI for me and drafts an email I'd actually send", and A does neither. The pull is modest |
| B | **4** | It matches the ops lead's words step for step, and the analyst approves, edits or rejects every proposal. Compliance's "see the whole trail" is designed in. Risk: if drafts are poor, review time grows ("if my people spend longer checking its work…") |
| C | **3** | The same help as B, but less predictable from one break to the next, so it is harder to trust ("I don't want a robot second-guessing them"). Compliance must explain to the regulator why it took a path ("if it can't show its working, it doesn't go live") |

#### Security (25): data, access, approvals and misuse

| Option | Score | Evidence |
|---|---|---|
| A | **5** | It touches SOPs only: no SSI data, no tools, no writes. Remaining risk is a poisoned or outdated SOP (a threat seed), handled with Guardrails grounding and SOP ownership |
| B | **4** | It reads SSIs through **masked**, read-only lookups (SC-11). The path is fixed, so injected email text can only affect the *draft*, never which tools run or whether approval happens, and the named approver sees the draft. Not a 5: SSI data does pass through the system, and the draft can still be manipulated |
| C | **2** | More tools and more freedom to act means a wider attack surface (Day 5 worked cell). Injection through counterparty email could steer *tool choice*. Excessive agency is a risk on the batch write. Manageable with narrow read-only tools and a code-enforced interrupt, but the open risks are larger than A or B. Raised if the red-team (3.8) finds no gaps after the fixes |

---

## 4. Does the ranking survive other weights? (Day 5, Lab 4)

| Weight set (fit / cost / feasibility / adoption / security) | A | B | C | Leader | Margin |
|---|---|---|---|---|---|
| **Base, locked: 30 / 15 / 15 / 15 / 25** | 3.80 | **3.85** | 2.75 | **B, narrowly** | 0.05 |
| Day 5 deck example: 30 / 20 / 20 / 15 / 15 | 3.80 | 3.80 | 2.75 | A and B tied | 0.00 |
| Fit-heavy: 40 / 10 / 15 / 15 / 20 | 3.50 | **3.90** | 3.00 | **B** | 0.40 |
| Cost-heavy: 20 / 35 / 15 / 15 / 15 | **4.10** | 3.65 | 2.35 | **A** | 0.45 |
| Security-heavy: 20 / 10 / 15 / 15 / 40 | **4.10** | 3.90 | 2.60 | **A** | 0.20 |
| Adoption-heavy: 25 / 15 / 15 / 30 / 15 | 3.65 | **3.85** | 2.80 | **B** | 0.20 |
| Equal: 20 / 20 / 20 / 20 / 20 | **4.00** | 3.80 | 2.60 | **A** | 0.20 |

**What this says:**
- **C never leads** under any reasonable weights.
- **The leader switches between A and B.** B leads when fit or adoption matter most, and A leads when
  cost or security dominate, or when the weights are equal. Under the Day 5 rule, the recommendation has
  to say this out loud.

---

## 5. What separates A and B: the floor screen

The tie is broken by a rule agreed on Day 2, **before** any scoring. The floor is "the least worth
shipping" ([criteria sheet](../02-value/README.md#the-criteria-sheet)). An option that cannot reach the
floor of the primary metric is not worth shipping, whatever its weighted total. This is the same logic as
the Day 5 rule that an option which cannot meet the safety metric cannot score high.

| Screen (agreed Day 2) | A | B | C |
|---|---|---|---|
| SC-01 net minutes per break can reach the floor of ≤ 16 | ❌ Best case ~17 min, even generously (SOP search as "a quarter of the job", ~5.5 min, gives 16.5) | ✅ 14.2 min (plan A) | ✅ ≤ 14.2 min (G) |
| SC-10 unapproved messages or writes = 0 | ✅ No actions | ✅ By construction | ⚠️ Only with a code-enforced interrupt |
| SC-11 no account numbers in logs | ✅ SSIs never touched | ✅ Masked lookups | ⚠️ Depends on what the loop logs |

**Result:** A is the safest and cheapest, but it **cannot deliver the outcome the sponsor is buying**.
B passes every screen at the lowest rung. **B is preferred.** A remains the fallback, and a quick win for
general SOP Q&A.

---

## 6. Challenging my own matrix (Day 5, Lab 5)

| Challenge (Day 5) | My answer |
|---|---|
| Where is the evidence? | Every cell cites a doc or a number. The thinnest are **C fit (G)** and **C cost (G: 6 loop calls)** |
| What is a guess? | C's fit, the C loop cost, all build costs (A), and B's coverage on messy emails |
| Are the weights the client's? | Yes. Each weight cites an interview line or a criterion. Security at 25 is above the deck's example of 15 because compliance and information security are gatekeepers here |
| Is any option scored as a label? | Possibly "agent" in C's security score. The mitigation is to score C as designed, with read-only tools and a code-enforced interrupt. That is why it gets 2, not 1 |
| Does the ranking survive? | Only between A and B, and the floor screen decides that. C never leads |
| What is missing? | **Real token counts** (the 1.7 cost model) and a **model classify spike on messy emails** ([spike log](spike-log.md)). Both could move B against C on fit and cost. Neither is likely to rescue A on the SC-01 floor |

**The two weakest scores, and what to do about each:**
1. **C fit (4, G):** run the Bedrock spike on the email-sourced and edge tickets, and compare coverage between
   the fixed extraction step (B) and the tool loop (C).
2. **C cost (1, from a guess of 6 calls):** count C's real calls per break on 10 tickets with the backend in
   non-mock mode. Even at 3 calls, C stays the most expensive per break, so the score is unlikely to move.
