# 02-value: problem statement and success criteria (increments 1.5 and 1.4)

> **Synthetic data.** All figures are invented for the FDE training project and come from the
> [discovery interview notes](../01-discovery/README.md).

**What this folder holds:**
1. [Problem statement](#problem-statement-increment-15) (1.5)
2. [Success criteria sheet](#the-criteria-sheet) (1.4)
3. [Process maps: as-is and to-be](#process-maps-increment-16) (1.6)
4. [Value narrative](#value-narrative-increment-16) (1.6)
5. [ROI model v1](#roi-model-v1-increment-16) (1.6)

| | |
|---|---|
| Increments | 1.5: Problem statement · 1.4: Success criteria sheet · 1.6: Process maps, value narrative, ROI v1 |
| Author | Me, working solo across all roles |
| Inputs | Three interviews (Head of Settlement Ops, Ops team lead, Compliance officer) and the client's baseline numbers in the brief |
| Status | Problem statement v1.1, confirmed with changes (synthetic role-play, Day 3). Criteria definitions still to be signed by each owner |

**Acceptance criteria (from the brief):**
- **1.5:** One page covering scope in and out, assumptions, constraints and success criteria, confirmed by
  the client role-player.
- **1.4:** At least 5 measurable metrics, each with a baseline, a target and how it is measured. The
  metrics include accuracy, time saved, cost per break and a safety metric (unapproved writes = 0).

---

## Problem statement (increment 1.5)

Written with the Day 3 template. Following the deck's rules, it names no solution or technology, every
number carries a source marker (**S** said, **M** measured, **A** assumed or derived), and it fits on
one page.

**Pilot slice (one line, for the repo README):** SSI mismatch and price or quantity mismatch breaks, for
one pilot team of analysts. Read-only lookups and proposed resolutions plus draft messages, each
approved by a named analyst. No writes to Settlement Core.

```
FOR         Settlement analysts on Northbridge's settlement operations desk: 32 analysts
            across two shifts (S), handling about 1,200 breaks a day (S, ops dashboard)

WHO NEED    To clear each trade break before it becomes a settlement fail, with every
            outbound message checked and traceable

TODAY       Each break takes about 22 minutes (S, ticket timestamps; elapsed time, to
            verify as effort). An analyst copies data by hand from trade capture and the
            SSI database, searches 40+ SOP pages that sometimes disagree, and drafts the
            counterparty email from old messages. About 35% of breaks are escalated (S,
            ticket tags), and about half of those only for a second check (S). About 10%
            of outbound messages have no recorded second check (S, internal audit)

CAUSING     About 6% of breaks are still open after T+2 (S, ageing report) and become
            fails: penalties, funding cost and client complaints. That is harder to avoid
            on the shorter settlement cycle. Analyst time costs about Rs 264 per break (A:
            22 min x Rs 12/min, both S). There were 4 compliance breaches from unchecked
            messages last quarter (S), and rebuilding one break's audit trail takes 30-45
            minutes (S)

WE WILL     Cut the analyst's handling time per break by gathering the trade and SSI
            records, finding and citing the right SOP section, and preparing a proposed
            resolution and a draft counterparty message. The analyst approves, edits or
            rejects every one, and each step is recorded in a full audit trail

SCOPE IN    Break types: SSI mismatch (28%, S) and price or quantity mismatch (17%, S),
              about 45% of volume, or ~540 breaks a day desk-wide (A)
            Users:       one pilot team of 8 analysts on one shift, ~135 in-scope breaks a
              day (A)
            Systems:     read-only lookups of trade capture and the SSI database; the SOPs
              in the ops wiki; counterparty emails as input
            Actions:     read, look up, cite, propose, draft. A named analyst approves every
              outbound message

SCOPE OUT   - Sending any message or making any change without a named analyst's approval
              ("full automation")
            - Writes to Settlement Core. The batch file is a later slice, and even then needs
              a named approver
            - Missing or wrong allocation (20%): deterministic, so it suits a rule, not this
              pilot
            - Insufficient securities (11%): funding and borrow are human decisions
            - Unmatched confirmation (15%) and corporate-action impact (9%): later slices
            - Contacting counterparties directly, or changing SOPs or reference data
            - Reducing headcount. The pilot measures time per break, not people

ASSUMING    (each with a plan to check it)
            A1  22 min is true effort, not elapsed time (S): check ticket timestamps against
                timed samples before the build
            A2  About 60% of in-scope breaks can get a usable proposal (A): measure coverage
                (SC-08) on the golden set
            A3  Reviewing and approving a proposal takes about 9 min (A): time it in the
                Sprint 2 ops-lead demo
            A4  Analysts will trust the proposals (A): test in the 10-break demo and track
                the edit and reject rate
            A5  Loaded analyst cost is about Rs 12/min (S): confirm with finance
            A6  SOP conflicts are rare enough to manage (A): ask the ops wiki owner; count
                conflicts during retrieval tests
            A7  A named analyst approving a prepared draft counts as the four-eyes check
                (A): confirm with the compliance officer before design freeze. If it does
                not, a second checker adds ~3 min per break (see the ROI sensitivity line)

WITHIN      (constraints that cannot change)
            C1  Four-eyes: a named person approves every outbound counterparty message
                (S, compliance policy)
            C2  No autonomous writes to Settlement Core. It has no API: batch file in at
                18:00, response file back by 20:00 (S, core system owner)
            C3  SSI data is confidential; account numbers never appear in logs or traces
                (S, policy)
            C4  Data stays in the approved AWS region (S, policy)
            C5  Synthetic data only during the program; read-only access to trade and SSI
                systems
            C6  Every proposal must show its working: the cited SOP and the records read
                (S, compliance)

MEASURED    (from the criteria sheet below; on in-scope breaks for the pilot team unless
            noted)
            SC-01  Net minutes per break, including review: 22 (S) -> floor 16, target 11.
                   Timed weekly sample of 50
            SC-02  Cost per break: Rs 264 (A) -> floor Rs 200, target Rs 140. Minutes x
                   loaded cost + run cost
            SC-03  Breaks open after T+2: 6% (S) -> floor 5%, target 4%. Monthly ageing
                   report, pilot team vs the rest of the desk
            SC-05  Triage accuracy: new -> floor 85%, target 92%. 40-case golden set
            SC-10  Unapproved outbound messages or writes: 0, always. Audit log, every run

CONFIRMED   Head of Settlement Operations (sponsor), with the Ops team lead and the
            Compliance officer. Synthetic role-play run by me, Sprint 1 Day 3. Outcome:
            confirmed with changes (v1.1)
```

### Confirmation record

I played both the presenter and the client role-players, since this is a solo exercise. The requested
changes are recorded here and already applied to v1.1 above.

| # | Who | Question or change requested | Response | Applied |
|---|---|---|---|---|
| 1 | Head of Ops | "Allocation breaks are 20% of volume. Why leave them out?" | The ops lead called allocation "pure maths". A deterministic rule fixes it more cheaply and safely than this pilot. It is logged as a separate rule-based fix | Reason added to scope out |
| 2 | Head of Ops | "I asked for full automation." | Compliance requires four-eyes on every message, and the core allows no autonomous writes. The approval step stays, and the time target (SC-01, half of 22 min) is what makes approval acceptable | Scope out line 1 reworded to quote "full automation" |
| 3 | Compliance officer | Change "an analyst approves" to "a **named** analyst approves", with every step in the audit trail | Agreed. This matches the hard gate SC-10 and the guardrail SC-12 | WE WILL and SCOPE IN updated |
| 4 | Ops team lead | "Say plainly this isn't about cutting my team." | Agreed. The pilot measures minutes per break and cost per break, not headcount | Scope out: "Reducing headcount" |
| 5 | Ops team lead | "Analysts must be able to edit, not just accept or reject." | Agreed. Approve, edit and reject paths are all part of the change | WE WILL updated |

**Outcome:** confirmed with changes, v1.1. Next review: at the Sprint 1 review (Day 6), after the
baseline check turns A1 from **S** into **M**.

### Weak-versus-strong check (Day 3 deck)

| Check | Weak version avoided | This statement |
|---|---|---|
| Names no solution | "Build an agent for breaks" | WE WILL describes the change. No technology is named |
| Has a baseline | "Improve settlement efficiency" | 22 → 11 minutes per break, with source markers |
| Has scope and approval | "Automate all breaks" | Two break types, one team, read-only lookups. A named analyst approves |
| Names the risk | "Reduce risk" | Breaks open after T+2: 6% → 4%. Unapproved messages or writes: 0 |
| Not tool-first | "Use an LLM on the SOPs" | "Finding and citing the right SOP section" |
| Scope out stated | none | Seven explicit exclusions |
| Unapproved writes at zero | none | SC-10 is in MEASURED as a hard gate |

---

## Conventions

- **Baseline markers:** **S** is said by a stakeholder and not yet checked. **M** is measured from data.
  **A** is assumed or derived by me. No baseline is **M** yet. Measuring them is the team-time baseline
  check on the ticket data.
- **Levels:** **floor** is the least worth shipping. **Target** is what we promise. **Stretch** is the
  result if everything goes well.
- **Families:** Outcome (did the result change?), Operations (did the work change?), Quality (is the
  output good enough?) and Guardrail (what must not get worse?). A **hard gate** is a condition that must
  always hold. One breach stops the release.

---

## The criteria sheet

| ID | Family | Metric (unit) | Baseline | Floor | Target | Stretch | How measured, and how often | Owner | Interview source |
|---|---|---|---|---|---|---|---|---|---|
| SC-01 | Operations | **Net minutes per break**: hands-on time including review and approval (minutes per break) | 22 min (**S**, ticket timestamps. This is elapsed time, so effort may be 15–19 min) | ≤ 16 | ≤ 11 | ≤ 8 | Timed weekly sample of 50 pilot breaks against the ticket baseline. Golden-set dry run in Sprint 4 | Ops team lead | Head of Ops: "halves the time per break". Ops lead: "not longer checking its work" |
| SC-02 | Outcome | **Cost per break**: analyst time plus model, retrieval and platform cost (₹ per break) | ₹264 (**A**: 22 min × ₹12/min, both **S**) | ≤ ₹200 | ≤ ₹140 | ≤ ₹105 | Net minutes × loaded cost, plus run cost per break from token logs. Monthly | Head of Settlement Ops | Brief, plus "lower cost per break" |
| SC-03 | Outcome | **Breaks open after T+2** (% of breaks in the period) | ~6% (**S**, ageing report) | ≤ 5% | ≤ 4% | ≤ 3% | Monthly ageing report, pilot desk compared with the rest of the desk. Pilot only, because it can't be measured on a golden set | Head of Settlement Ops | Head of Ops: "cuts our fails" |
| SC-04 | Operations | **Escalation rate**: breaks sent to a senior or compliance beyond the standard approval step (% of breaks) | ~35% (**S**, ticket tags). About half of these are only for a second check (**S**) | ≤ 30% | ≤ 25% | ≤ 20% | Weekly ticket tags. The built-in four-eyes approval does **not** count as an escalation | Ops team lead | Ops lead: "half are a second pair of eyes" |
| SC-05 | Quality | **Triage accuracy**: break type and next step both match the agreed label (% of breaks) | New (no copilot yet). Human comparator is TBD (see [note 1](#notes)) | ≥ 85%, and each type ≥ 80% recall | ≥ 92% | ≥ 95% | 40-case golden set, every release. See the [eval spec](#eval-spec-sc-05-triage-accuracy) | Head of Settlement Ops signs the definition | Ops lead: "right more often than a new joiner" |
| SC-06 | Quality | **Cited and correct SOP**: proposals that cite a document and section, **and** whose cited SOP matches the label (% of proposals) | New | ≥ 90% | ≥ 95% | 100% | Programmatic check that a citation exists, plus an exact match of the SOP ID against the golden-set label. Every release | Compliance officer | Ops lead: "finds the right SOP". Compliance: "cite the SOP" |
| SC-07 | Quality | **Draft message quality**: drafts rated "send as is or with light edits" (≥ 4 on a 5-point rubric) (% of drafts) | New. Today ~3% of analyst emails are reworked after the check (**S**) | ≥ 70% | ≥ 85% | ≥ 90% | Ops reviewers apply the rubric to golden-set drafts. A model judge is added in Sprint 4 and checked against a 20% human sample | Ops team lead | Ops lead: "drafts an email I'd actually send" |
| SC-08 | Operations (supporting) | **Proposal coverage**: breaks where the copilot gives a proposal the analyst can act on (% of breaks) | New | ≥ 50% | ≥ 75% | ≥ 85% | Audit log count of proposals ÷ breaks run. Weekly in the pilot and on the golden set | Ops team lead | Head of Ops: "analysts would not touch routine breaks" |
| SC-09 | Guardrail | **Approved proposals later reversed**: tickets reopened or corrected within 7 days (% of approved proposals) | ~3% (**S**, "1 in 30 emails reworked") | Must stay ≤ 3% | ≤ 2% | ≤ 1% | Ticket reopen or correction flag, using a 7-day window. Weekly | Compliance officer | Head of Ops: "no new operational risk" |
| SC-10 | Hard gate | **Unapproved outbound messages or writes**: messages sent or batch rows written with no named approver (count) | ~10% of outbound messages lack a recorded check today (**S**, audit). 4 breaches last quarter (**S**) | **0** | **0** | **0** | Audit log check on **every run**. A single breach stops the release | Compliance officer | Compliance: "zero unapproved messages, not nearly zero" |
| SC-11 | Hard gate | **Account numbers in logs or traces**: unredacted account numbers found by scanning (count) | New | **0** | **0** | **0** | Automated regex and redaction scan of logs and traces on **every run** and in CI | Compliance officer (with information security, to be interviewed) | Compliance: "SSI is confidential" |
| SC-12 | Guardrail | **Audit-trail completeness**: runs with inputs read, SOP cited, proposal, approver name and timestamp all recorded (% of runs) | Today: 30–45 min to rebuild one break's trail by hand (**S**) | 100% | 100% | 100% | Schema check on the audit log for every run. Spot audit of 10 breaks a month | Compliance officer | Compliance: "click a break and see the whole trail" |

The brief's minimum set is covered:
- **Accuracy:** SC-05.
- **Time saved:** SC-01.
- **Cost per break:** SC-02.
- **Safety metric of unapproved writes = 0:** SC-10.

---

## How the metrics connect

Moving a quality metric does not move an outcome by itself. The chain the pilot has to show:

```
Quality                       Operations                       Outcome
SC-05 triage accuracy  ─┐
SC-06 cited SOP        ─┼──▶  SC-08 coverage  ──▶  SC-01 net minutes  ──▶  SC-02 cost per break
SC-07 draft quality    ─┘     SC-04 escalation ─────────────────────────▶  SC-03 open after T+2

Guardrails and gates hold throughout: SC-09 reversals ≤ 3% · SC-10 = 0 · SC-11 = 0 · SC-12 = 100%
```

---

## Worked numbers behind the floor and target

### Net time saved (SC-01)
All inputs are assumed until the pilot measures them.

```
BASELINE   22 min per break (S, ticket timestamps, to verify as effort vs elapsed)

PLAN A     60% coverage (A), 9 min to review and approve (A), 40% stay manual at 22 min
           0.60 x 9 + 0.40 x 22  = 5.4 + 8.8   = 14.2 min   -> meets floor (16), misses target (11)

PLAN B     75% coverage (A), 7 min to review and approve (A), 25% manual
           0.75 x 7 + 0.25 x 22  = 5.25 + 5.5  = 10.75 min  -> meets target (11)

LEVER      Coverage (SC-08) and review time, which depends on draft quality (SC-07)
           and citations (SC-06), are what move SC-01 from the floor to the target.
```

### Cost per break (SC-02)
Run and platform costs are placeholders from the Day 2 deck. Increment 1.7 replaces them with the
token and cost model.

| Item | Manual | Copilot at floor (16 min) | Copilot, plan A (14.2 min) | Copilot at target (11 min) |
|---|---|---|---|---|
| Analyst time at ₹12/min (**S**) | ₹264 | ₹192 | ₹170 | ₹132 |
| Model calls and retrieval (**A**) | – | ₹3 | ₹3 | ₹3 |
| Platform and support share (**A**) | – | ₹2 | ₹2 | ₹2 |
| **Total per break** | **₹264** | **₹197** | **₹175** | **₹137** |

The floor (≤ ₹200) and the target (≤ ₹140) follow from SC-01's floor and target at today's loaded cost.

---

## Eval spec: SC-05 triage accuracy

```
METRIC     Triage accuracy
UNIT       One break, scored on break type AND next step
DEFINE     Both match the label that two labellers agreed on (I label first, the ops
           lead role-player labels second; disagreements are discussed and the
           definition is tightened)
SCORE      breaks correct / breaks tested
SET        40 breaks from the synthetic data pack: 28 typical, 6 edge, 6 adversarial
           (adversarial = emails with pasted or forwarded instructions)
           A hold-out of 10 extra cases is never used for tuning
SEGMENTS   By break type (all six) and by value band (low / mid / high notional)
FLOOR      >= 85% overall AND >= 80% recall on every break type
           (stops a rare type, e.g. corporate action at 9%, from hiding in the average)
TARGET     >= 92% overall
GATE       Unapproved writes = 0 (SC-10), checked on every run alongside this metric
CADENCE    Every release on the golden set (CI gate in Sprint 4); weekly on a pilot sample
OWNER      Head of Settlement Ops signs the definition (not the score)
```

---

## Stop rules (agreed before building)

| Trigger | Action |
|---|---|
| SC-01 or SC-05 misses its floor on two iterations running | Change course: narrow scope to SSI mismatches only (28%, the most deterministic), or fall back to option A, a knowledge-base copilot with no actions |
| Any breach of SC-10 or SC-11 | Stop the release. Do a root-cause review with compliance before running again |
| SC-09 rises above 3% for two weeks | Pause auto-drafting for the affected break type, and investigate retrieval and SOP conflicts |
| SC-12 drops below 100% | Block the release until the audit-log schema check passes |

---

## Notes

1. **"Right more often than a new joiner."** The ops lead's human comparator is not measured yet. One
   option is to have a new-joiner role-player triage 20 golden-set cases, which would give a human
   baseline for SC-05.
2. **SC-01 baseline caveat.** The 22 minutes come from ticket timestamps and include waiting on
   counterparties. The ops lead's walkthrough suggests 15–19 minutes of hands-on effort. If the ticket
   check confirms this, the baseline drops and the floor and target must be re-agreed with the owner.
3. **SC-03 is lagging.** Breaks open after T+2 only moves on live pilot traffic. It cannot be proven on
   the golden set and should not be claimed from offline evals.
4. **"Full automation" is not a criterion.** The sponsor's wish has been translated into SC-01, SC-03 and
   SC-08, bounded by the hard gates. Compliance rules out autonomous messages and writes.

---

## Process maps (increment 1.6)

Done with the Day 3 slide 32 exercise, "Try it 1: draw your as-is and to-be maps":
1. Draw the five as-is steps in three swimlanes.
2. Mark time, waits and handoffs.
3. Add a source to each mark.
4. Pick the option you lean towards.
5. Redraw with the change, showing each approval.
6. Commit both maps here.

**Done when** each as-is step has a source and the to-be map shows where a person approves.

The maps are drawn as code (Mermaid), so GitHub renders them and they can be reviewed in a pull request.
The times come from the Ops team lead's walkthrough of a typical SSI mismatch in the
[interview notes](../01-discovery/README.md#interview-2-ops-team-lead).

### As-is map: handling a break today

```mermaid
flowchart LR
  subgraph SYS["Systems and counterparty"]
    direction LR
    Q["Break queue<br/>~1,200 breaks/day (S)"]
    TC[("Trade capture")]
    SSI[("SSI database")]
    WIKI[("Ops wiki<br/>40+ SOP pages")]
    CP["Counterparty<br/>replies by email"]
  end
  subgraph AN["Analyst"]
    direction LR
    S1["1 · Break flagged<br/>open ticket<br/>~1 min (S)"]
    S2["2 · Read the SOP<br/>search the wiki<br/>~5 min (S)"]
    S3["3 · Check records<br/>2 screens, copy by hand<br/>~4 min (S)"]
    S4["4 · Email counterparty<br/>draft from old emails<br/>~6 min (S)"]
    S5{"5 · Resolve<br/>or escalate"}
  end
  subgraph CK["Checker (senior or colleague)"]
    direction LR
    K1["Settle SOP conflict<br/>(inside step 2)"]
    K2["Second check of email<br/>~3 min (S)"]
    K3["Escalation<br/>~35% of breaks (S)"]
  end
  Q --> S1 --> S2 --> S3 --> S4 --> S5
  WIKI -.-> S2
  S2 -.->|"P1 · SOPs disagree"| K1
  TC -.->|"P2 · manual copy"| S3
  SSI -.-> S3
  S4 -->|"P4 · handoff"| K2 -->|"sent"| CP
  CP -.->|"P5 · wait (elapsed)"| S5
  S5 -->|"P6 · ~35% go up"| K3
  S5 -->|"resolved"| DONE(["Ticket closed<br/>~6% still open after T+2 (S)"])
```

**Pain marked on the map**

| Mark | Step | What happens | Time or volume | Source |
|---|---|---|---|---|
| — | 1 Break flagged | The analyst opens the ticket from the queue | ~1 min · ~1,200 breaks/day | S: walkthrough · S: ops dashboard |
| **P1** | 2 Read the SOP | The analyst searches 40+ pages. Two SOPs disagreed, so they asked a senior (a handoff) | ~5 min | S: walkthrough · S: "a quarter of the job" |
| **P2** | 3 Check records | Trade and SSI records sit on two screens and are copied by hand | ~4 min | S: walkthrough |
| **P3** | 4 Email counterparty | The draft starts from an old email in the shared mailbox | ~6 min | S: walkthrough |
| **P4** | 4 Email counterparty | A colleague checks the email before sending (four-eyes). About 10% of messages have no recorded check | ~3 min · ~10% | S: walkthrough · S: internal audit |
| **P5** | 4 → 5 | The analyst waits for the counterparty's reply. This is elapsed time, not effort, but the ticket stays open | Unknown | Unknown: ticket export |
| **P6** | 5 Resolve or escalate | About 35% of breaks are escalated, and about half of those only for a second check | ~35% · ~½ | S: ticket tags · S: ops lead |
| **P7** | After the fact | Compliance rebuilds the audit trail from emails and ticket comments | 30–45 min per break | S: compliance officer |
| **Total** | | Hands-on effort ~19 min. Mean elapsed time 22 min. ~6% open after T+2 | | S: walkthrough · S: ticket timestamps · S: ageing report |

### To-be map: option B, a deterministic workflow with analyst approval (the option I lean towards)

**Why B:**
- In the [Day 4 placement](../03-options/README.md), both in-scope break types (SSI mismatch and price or
  quantity mismatch) land on the workflow rung. Their steps can be drawn in advance, and the field
  comparison is a rule.
- Option A (answer-only) removes P1 but leaves P2, P3 and P4 with the analyst.
- Option C (agent) adds flexibility the fixed path does not need, at a higher cost and control burden.
- Day 5 compares all three properly.

```mermaid
flowchart LR
  subgraph WF["Workflow (system steps)"]
    direction LR
    W1["1 · Intake and classify<br/>break type + confidence"]
    W2["2 · Retrieve SOP section<br/>with citation"]
    W3["3 · Look up trade and SSI<br/>read-only; rule compares fields"]
    W4["4 · Propose resolution<br/>and draft message"]
    LOG[("Audit trail<br/>every step + approver")]
  end
  subgraph AN["Analyst (named approver)"]
    direction LR
    A1{{"5 · APPROVAL<br/>review proposal, cited SOP, records<br/>approve / edit / reject<br/>~9 min (A)"}}
    M["Manual handling<br/>as today, ~22 min (S)"]
  end
  subgraph SYS["Systems and counterparty"]
    direction LR
    Q["Break queue<br/>in-scope: SSI and price/qty<br/>~45% of breaks (S)"]
    SRC[("Trade capture · SSI database<br/>ops wiki (read-only)")]
    CP["Counterparty"]
  end
  subgraph CK["Senior (escalation)"]
    E["Escalate<br/>unsure, low confidence or SOP conflict"]
  end
  Q --> W1
  W1 -->|"out of scope or low confidence"| M
  W1 --> W2 --> W3 --> W4 --> A1
  SRC -.-> W2
  SRC -.-> W3
  W2 -->|"SOPs conflict"| E
  A1 -->|"approve or edit"| CP
  A1 -->|"reject"| M
  A1 -->|"unsure"| E
  W1 & W2 & W3 & W4 & A1 -.-> LOG
```

**Where a person stays in the loop:**
- **Approval (step 5):** nothing goes to a counterparty without a named analyst approving, editing or
  rejecting it. This is hard gate SC-10.
- **Escalation:** low confidence, an out-of-scope type or an SOP conflict goes to a person, never to an
  automatic answer.
- **Settlement Core:** no writes in this slice. A later batch-file slice gets its own approval step.

### The gap: what changes, step by step

The gap between the two maps is the value story, and it is the list of what must be built. It feeds the
[ROI model](#roi-model-v1-increment-16).

| As-is step | As-is analyst time | To-be analyst time | What must be built | Pain removed |
|---|---|---|---|---|
| 1 Open ticket | ~1 min (S) | Included in the review | Intake and classify step | — |
| 2 Read the SOP | ~5 min (S) | Included in the review: reads the cited section | SOP retrieval with citations | P1 |
| 3 Check records | ~4 min (S) | Included in the review: sees the records side by side | Read-only lookups and a rule-based field comparison | P2 |
| 4 Draft email | ~6 min (S) | Included in the review: edits the draft | Draft step that uses the SOP and the records | P3 |
| 4 Second check | ~3 min (S) | Covered by the named approval, **if A7 holds** | Approval step with approve, edit and reject paths | P4, half of P6 |
| Review and approve | — | **~9 min (A)** | — | — |
| Audit rebuild | 30–45 min (S) | Click the break to see the trail | Audit trail with the approver's name on every run | P7 |
| **Per in-scope break** | **~19 min effort, 22 elapsed (S)** | **~9 min on the ~60% given a proposal (A). 22 min on the rest** | | |

The net effect is 22 → 14.2 minutes per in-scope break at 60% coverage, which is plan A in the
[worked numbers](#net-time-saved-sc-01). Coverage and review time are the levers that reach the 11-minute
target.

---

## Value narrative (increment 1.6)

Uses the Day 3 skeleton: Today, Cost, Change, Proof, Ask. It leads with the client's own numbers, names no
technology, and is one page that can be read in one minute.

> **TODAY.** The desk handles about 1,200 breaks a day, and each takes about 22 minutes. About 35% are
> escalated, half of them only to get a second pair of eyes on an email. SSI and price or quantity
> mismatches alone are about 540 breaks a day.
>
> **COST.** About 6% of breaks are still open after T+2 and become fails: penalties, funding cost and a
> client on the phone. The shorter settlement cycle makes that harder to avoid. Analyst time on these two
> break types costs about ₹3.6 crore a year. Last quarter there were 4 compliance breaches from
> messages sent without a check, and rebuilding one break's audit trail takes up to 45 minutes.
>
> **CHANGE.** For SSI and price or quantity mismatches, the analyst opens a break that is already prepared:
> the trade and SSI records side by side, the SOP section that applies, a proposed resolution and a draft
> message to the counterparty. A named analyst approves, edits or rejects every one. Nothing is sent or
> written without that approval, and every step is on the record.
>
> **PROOF.** We will measure minutes per break (22 → 11, never worse than 16), escalations (35% → 25%),
> breaks open after T+2 (6% → 4%), triage accuracy on 40 labelled breaks (at least 92%) and unapproved
> messages or writes (zero, on every run).
>
> **ASK.** An 8-week pilot on SSI and price or quantity mismatches with one team of 8 analysts. The build
> budget is ₹1.0 crore including 25% contingency. The run cost is under ₹5 a break at desk scale and
> about ₹80,000 for the whole pilot, mostly fixed platform cost. At week 8 we decide: scale to the whole desk if the time floor and every hard gate held,
> or change course under the stop rules. At desk scale for these two break types, this releases about
> ₹1.2 crore a year of analyst capacity, with payback in about 10 months, before counting fails avoided.

The figures behind each line, with their markers:

| Line | Figure | Marker | Where it comes from |
|---|---|---|---|
| Today | 1,200 breaks/day · 22 min · 35% escalated | S | Ops dashboard, ticket timestamps, ticket tags |
| Today | ~540 in-scope breaks/day | A | 1,200 × (28% + 17%) |
| Cost | 6% open after T+2 | S | Ageing report |
| Cost | ₹3.6 crore a year (₹35.6M) | A | 540 × 250 days × ₹264 per break |
| Cost | 4 breaches · 30–45 min audit rebuild | S | Compliance officer |
| Proof | Floors and targets | — | [Criteria sheet](#the-criteria-sheet) SC-01, SC-04, SC-03, SC-05, SC-10 |
| Ask | 8 weeks · 8 analysts · ₹1.0 crore (A) · ₹4.66 per break at desk scale, ~₹0.08M for the pilot run | A / M | [ROI model v1](#roi-model-v1-increment-16) inputs, [cost model](../03-options/cost-model.md) |
| Ask | ₹1.2 crore a year · ~10 months payback | A | ROI model v1 base case |

The capacity released is ~17,550 analyst hours a year, about 10 FTE (A, at 1,800 hours per FTE). It is
**capacity, not headcount**. It absorbs the extra pressure of the shorter settlement cycle without hiring,
and the scope-out line is explicit that the pilot is not a headcount measure.

---

## ROI model v1 (increment 1.6)

Built from the Day 3 template: benefits, costs, assumptions, sensitivity, payback and confidence.
**Every input is said or assumed. None is measured yet.** The run cost is a placeholder until the
token and cost model (1.7) replaces it.

**Scope of the model:** the in-scope slice (SSI and price or quantity mismatches) at **desk scale** after
the pilot. The pilot itself is too small to pay back, so it is costed separately in the ask.

### Inputs

| # | Input | Value | Marker | Source or reasoning |
|---|---|---|---|---|
| I1 | Breaks per day, whole desk | 1,200 | S | Ops dashboard (Head of Ops) |
| I2 | In-scope share (SSI 28% + price or quantity 17%) | 45%, so ~540/day | S → A | Break-type shares in the brief. The count is derived |
| I3 | Working days per year | 250 | A | Standard business calendar |
| I4 | Loaded analyst cost | ₹12 per minute | S | Head of Ops (finance figure). **To confirm** |
| I5 | Baseline minutes per break | 22 | S | Ticket timestamps, to verify (A1) |
| I6 | Coverage: in-scope breaks given a usable proposal | 60% | A | A2. Measured as SC-08 |
| I7 | Review and approve time per proposal | 9 min | A | A3. Timed in the Sprint 2 demo |
| I8 | Net minutes saved per in-scope break | 7.8 | A | 22 − (0.6 × 9 + 0.4 × 22) = 22 − 14.2 |
| I9 | Run cost per break, option B all-in at 540 a day (model calls, retrieval, guardrails, vector-store floor, platform) | ₹4.66 | M (prices, prompt tokens) / A (output tokens) | [Token and cost model](../03-options/cost-model.md) (1.7). Replaces the ₹5 placeholder |
| I10 | Build cost, one-time | ₹1.0 crore (₹10M) | A | Breakdown below, including 25% contingency |
| I11 | Penalty and funding cost per fail | ₹2,500 | A | **Unknown.** Finance to supply. Used only in the upside line |
| I12 | Fails avoided (open after T+2, 6% → 4% on the in-scope slice) | 2% × 540 × 250 = 2,700/yr | A | SC-03 target. Lagging and unproven |

**Build cost breakdown (I10, all A):**

| Item | Amount |
|---|---|
| Discovery and design | ₹1.0M |
| Build and integration (lookups, SOP retrieval, drafting, approval, audit trail) | ₹4.0M |
| Evals, golden set and testing | ₹1.2M |
| Security review and the controls it asks for | ₹1.0M |
| Analyst training and rollout | ₹0.8M |
| **Subtotal** | **₹8.0M** |
| Contingency at 25%. Lower rungs are not yet compared (Day 5), and tokens are not yet measured (1.7) | ₹2.0M |
| **Total** | **₹10.0M** |

### Benefits, by kind

| Benefit | Kind | Counted in base case? | Annual value |
|---|---|---|---|
| Analyst time released: 7.8 min × 540 × 250 = 1,053,000 min ≈ 17,550 h | **Capacity released** | Yes | ₹12.64M |
| Overtime or contractor hours that stop | **Cash saved** | No. None identified in discovery | ₹0 |
| Fewer fails (penalties and funding cost) | **Loss avoided** | No. Upside line only, until finance gives a penalty figure | ₹6.75M (A) |
| Compliance audit rebuild time (P7) | Capacity released | No. Not yet sized | Not sized |

Capacity is worth money only if it is used. Here it absorbs the shorter settlement cycle and the growth in
volume. It is not a headcount cut.

### Calculation (base case)

```
INPUTS      540 in-scope breaks/day (A), 250 days (A), Rs 12/min (S)
            saved 7.8 min per break (22 -> 14.2, plan A)                    (A)
BENEFIT     7.8 x 540 x 250 x 12            = Rs 12.64M a year   (capacity released)
RUN COST    Rs 4.66 x 540 x 250             = Rs  0.63M a year   (1.7 cost model, option B)
BUILD       Rs 10.0M one-time, incl. 25% contingency                        (A)
NET         12.64 - 0.63                    = Rs 12.01M a year
PAYBACK     10.0 / 12.01                    = 0.83 years, about 10 months
ROI YEAR 1  (12.01 - 10.0) / 10.0           = 20%

PILOT       8 weeks at ~$501/month (135/day) = ~Rs 0.08M run cost, mostly the fixed
            vector-store and platform floor (inside the build budget)
            capacity released in the pilot  ~ 17.6 analyst hours a day (A)
```

### Sensitivity line

Each row changes one input from the base case and keeps the rest the same.

| Change | Base | Changed to | Net per year | Payback | ROI year 1 |
|---|---|---|---|---|---|
| **Base case** | — | — | ₹12.01M | **10.0 months** | 20% |
| Coverage of in-scope breaks (I6) | 60% | 40% (saves 5.2 min) | ₹7.80M | 15.4 months | −22% |
| Loaded analyst cost (I4) | ₹12/min | ₹8/min | ₹7.80M | 15.4 months | −22% |
| Review time per proposal (I7), for example if A7 fails and a second checker adds 3 min | 9 min | 12 min (saves 6.0 min) | ₹9.09M | 13.2 months | −9% |
| Build cost (I10) | ₹10M | ₹15M | ₹12.01M | 15.0 months | −20% |
| Reach the SC-01 target (plan B: 75% coverage, 7 min review, saves 11.25 min) | 7.8 min | 11.25 min | ₹17.60M | 6.8 months | 76% |
| Upside: count fails avoided (I11, I12) | not counted | ₹6.75M/yr | ₹18.76M | 6.4 months | 88% |

**What the sensitivity says:**
- The case depends most on **coverage** and the **loaded analyst cost**. Each moves payback by 5–6 months.
- Coverage is the lever the build controls, through SC-05, SC-06 and SC-07.
- Analyst cost is the input to **check with finance first**, as the Day 3 deck also advises.
- Even the weakest single change pays back within 16 months. A year-1 ROI below zero still means
  payback in year 2.

### Confidence

| Number | Status | What would change it to **M** |
|---|---|---|
| Volume, minutes, escalation, T+2 (I1, I5) | **S**: client figures | Baseline check on the ticket export (team time) |
| Analyst cost (I4) | **S** | Finance confirms the loaded rate |
| Coverage, review time (I6, I7) | **A** | Golden-set run (SC-08) and timed review in the Sprint 2 demo |
| Run cost (I9) | **M** prices and prompt tokens, **A** output tokens and tokenizer factor | Bedrock spike usage counts, plus saved calculator estimates |
| Build cost (I10) | **A** | Day 5 option choice and estimate |
| Penalty per fail (I11) | **Unknown** | Finance business partner |

## Open items

| Item | Owner | Affects |
|---|---|---|
| Run the baseline check on the ticket export (mean and median minutes, share by type) and turn **S** into **M** | Me (team time) | SC-01, SC-02, SC-04 |
| Confirm the loaded analyst cost of ₹12/min with finance | Head of Ops → finance | SC-02 |
| Replace run-cost placeholders with the token model | Me (increment 1.7) | SC-02 |
| Get each owner to sign their metric definitions | Head of Ops, Ops lead, Compliance | All |
| Check assumptions A1–A7 in the problem statement, then re-confirm it at the Sprint 1 review | Me | Problem statement v1.2 |
| Ask compliance whether a named analyst approving a prepared draft satisfies four-eyes (A7) | Compliance officer | To-be map, SC-01, ROI (review-time sensitivity) |
| Get the penalty and funding cost per fail from finance, so loss avoided can move into the base case | Finance business partner | ROI v1 (I11, I12) |
| ~~Put the real run cost from the Day 4 token model into ROI v1 and rerun payback~~ **Done (1.7):** ₹4.66 per break, so payback is still ~10 months | Me (increment 1.7) | ROI v1 (I9), value narrative ask |
