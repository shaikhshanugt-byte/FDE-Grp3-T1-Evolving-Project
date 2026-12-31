# 03-options: solution options (Sprint 1)

> **Synthetic data.** Shares and evidence come from the project brief and the
> [discovery interview notes](../01-discovery/README.md).

**What this folder holds:**
1. [Solution spectrum scan](solution-spectrum-scan.md): the Solution Architect deliverable. It covers every rung, every component (build or buy), and the agent test. Feeds increment 1.8.
2. [Break types on the solution spectrum](#day-4-try-it-1-place-the-six-break-types): Day 4, Try it 1.
3. [Options trade-off matrix](options-matrix.md) (1.8): locked weights, 15 scored cells with evidence, weighted totals, 7 weight sets and the floor screen.
4. [Spike log](spike-log.md): keyword-rule baseline run on 10 and on 300 tickets. The Bedrock classify run is ready.
5. [Recommendation](recommendation.md): **option B, the deterministic workflow with named-analyst approval**, and when we would choose differently.

6. [Token and cost model](cost-model.md) (1.7): real AWS list prices, measured prompt tokens, three options costed, sensitivity, and the Pricing Calculator entry sheet. Rerun with `backend/scripts/cost_model.py`.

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
