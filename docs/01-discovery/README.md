# 01-discovery: stakeholder interview notes (increment 1.3)

> **Synthetic data.** Northbridge Securities and every person, number and quote below are invented
> for the FDE training project. No real client data is used.

| | |
|---|---|
| Client | Northbridge Securities (fictional), settlement operations desk |
| When | Sprint 1, Day 2 |
| Interviewer and note-taker | Me, working solo and wearing all five hats (Client Lead, Architect, Builder, Platform, Trust and Eval) |
| Interviews | 1. Head of Settlement Operations (sponsor) · 2. Ops team lead · 3. Compliance officer |
| Format | 15 minutes each, following the interview arc: open → walk the case → quantify → constraints → success and close |

## How to read these notes

Notes use the three buckets from the Day 2 deck: **fact**, **assumption** and **unknown**.

Every number carries a source marker:

| Marker | Meaning |
|---|---|
| **S** | Said by the interviewee and not yet checked |
| **M** | Measured from data, such as a ticket export or a report |
| **A** | Assumed by me, to be confirmed |

Quotes are exact. Success words are in **bold** inside the quotes so they can be lifted into the
[success criteria sheet](../02-value/README.md).

Because I ran every interview alone, each section ends with a **lens check**. It lists what each of the
five roles would have listened for, so nothing is missed by not having a team.

---

## Interview 1: Head of Settlement Operations (sponsor)

**Stance going in:** champion who wants "full automation". **Stance coming out:** still a champion. Open to
human approval if it is shown to cut handling time and fails.

### Open
I explained that the purpose was to understand how breaks are handled today and what a good result
would look like, not to pitch a solution. We agreed on 15 minutes and that I would take notes.

### Walk the case
- Her most recent escalation was an SSI mismatch with a European custodian on a bond trade, two days ago.
  The analyst found the mismatch quickly, but the corrected instructions took most of a day because the
  counterparty email went to the wrong mailbox.
- The trade settled one day late and was charged a penalty. She called it "small money but a big
  conversation with the client".

### Quantify
| Item | Value | Source |
|---|---|---|
| Trades confirmed and settled per day | ~40,000 | S (ops dashboard) |
| Breaks per day | ~1,200 | S (ops dashboard) |
| Breaks still open after T+2 | ~6% | S (ageing report) |
| Analysts on the desk | 32 across two shifts | S |
| Loaded analyst cost | ~₹12 per minute | S (finance figure, illustrative) |
| Share of breaks that are "routine" | Does not know; "ask the team lead" | Unknown |
| Settlement fail penalties | "Rising since the shorter cycle"; no figure given | Unknown |

### Constraints
- The shorter settlement cycle has cut the time available to fix a break. "We used to have a day; now we
  have hours."
- The pilot budget cap will be set **after** she has seen a cost model. She will not name a number before
  that.
- The board wants "no new operational risk" from AI.

### Success and close
- "Full automation" on a normal Tuesday means "analysts would not touch routine breaks". She defined
  routine as "the ones that follow the SOP".
- When I asked about the worst case: "A wrong instruction goes out, the trade fails, and I have a client
  and a regulator on the phone."
- When I asked whether a human approval step would be acceptable: "If it **halves the time per break** and
  **cuts our fails**, I don't care who presses the button."

**Playback (agreed):** You want the desk to clear breaks much faster and see fewer of them age past T+2.
You define routine as SOP-following breaks, and you will accept a human approval step if the numbers
move. You will set the budget once you have seen a cost model.

### Notes by bucket
```
FACTS     ~1,200 breaks/day (S, ops dashboard)
          ~6% open after T+2 (S, ageing report)
          ~₹12/min loaded analyst cost (S, finance)
          32 analysts, two shifts (S)
ASSUMED   "Routine" = SOP-following breaks, roughly half of the volume (A, check ticket tags)
          Fail penalties are material enough to show in an ROI (A, ask finance)
UNKNOWN   Share of routine breaks                  -> ops team lead
          Pilot budget cap                         -> sponsor, after cost model
          Penalty cost per fail                    -> finance (new stakeholder)
QUOTES    "Analysts would not touch routine breaks."
          "If it halves the time per break and cuts our fails, I don't care who presses the button."
          "No new operational risk."
PEOPLE    Finance business partner (penalty data) - new, not yet on the stakeholder map
```

### Lens check
| Lens | What I heard |
|---|---|
| Client Lead | The real ask is speed and fewer fails. "Full automation" is a proxy for that, not a hard requirement. |
| Architect | She doesn't mind where the agent stops, as long as it is fast. |
| Builder | The worst case is a wrong SSI going out, so SSI mismatches are the test case to get right first. |
| Platform | 1,200 breaks a day. The budget cap depends on our cost model, so cost per break must be credible. |
| Trust and Eval | "No new operational risk" becomes a guardrail metric, not a target. |

---

## Interview 2: Ops team lead

**Stance going in:** cautious about adoption. **Stance coming out:** supports it as an assistant. Worried
the copilot is a headcount play.

### Open
Same purpose and time as before. I told him I wanted to understand the work, not to assess his team.

### Walk the case
I asked him to walk me through the last break he handled himself, an SSI mismatch from this morning:
1. Opened the ticket from the break queue (about 1 min).
2. Pulled the trade from trade capture and the SSI record from the SSI database: two screens, copied by
   hand (about 4 min).
3. Searched the ops wiki for the SOP. Two SOPs disagreed on whether a phone call-back was needed, so he
   asked a senior (about 5 min).
4. Wrote the email to the counterparty, starting from an old email in the shared mailbox (about 6 min).
5. Got a colleague to check the email before sending, because "you don't send SSI details without a
   second pair of eyes" (about 3 min).
6. Updated the ticket, then waited for the counterparty to reply. The waiting is not his time, but it keeps
   the ticket open.

### Quantify
| Item | Value | Source |
|---|---|---|
| Hands-on time for the case above | ~19 min | S (walkthrough) |
| Mean handling time per break | ~22 min | S (ticket timestamps). He warned that it includes waiting time |
| SSI mismatch plus missing allocation share | "Over half"; ~55% | S (team tracker) |
| Breaks escalated to a senior or compliance | ~35% | S (ticket tags) |
| Escalations that are really just "a second pair of eyes" on an email | "Probably half of them" | S |
| Analyst emails that need rework after the check | "About 1 in 30" (~3%) | S |
| Time spent finding and reading SOPs | "A quarter of the job" | S |

### Constraints
- Analysts must keep the final say. "My analysts know what they are doing. I don't want a robot second-
  guessing them."
- He worries that management sees this as a way to cut headcount, which would kill adoption on the
  floor.
- Counterparty emails are free-form and often include forwarded threads from other parties. Some include
  instructions pasted in by third parties.
- Allocation breaks are "pure maths". The fix is deterministic once you have the block and the
  allocation file.

### Success and close
- "If it **finds the right SOP and fills in the trade and SSI for me**, and **drafts an email I'd actually
  send**, that's my day back."
- "It has to be **right more often than a new joiner** or nobody will trust it."
- "If my people spend longer **checking its work** than doing it themselves, it's dead."

**Playback (agreed):** The time goes into gathering data, finding the right SOP and drafting the email.
Analysts must stay in control, and the drafts have to be good enough to send with light edits. If
reviewing the copilot's work takes as long as the work itself, it has failed.

### Notes by bucket
```
FACTS     ~55% of breaks are SSI mismatch or missing allocation (S, team tracker)
          ~35% escalated; ~half of those are only for a second check (S, ticket tags)
          ~3% of drafted emails reworked after the check (S)
          Hands-on time ~19 min on a typical SSI break (S, walkthrough)
ASSUMED   Mean of 22 min is elapsed time, not effort; true effort is ~15-19 min (A, check timestamps)
          Allocation breaks need a rule, not an agent (A, confirm with SOP)
UNKNOWN   Handling time split by break type            -> ticket export
          How often the SOPs disagree                  -> ops wiki owner (new stakeholder)
          How many counterparty emails carry pasted instructions -> sample of the email pack
QUOTES    "My analysts know what they are doing."
          "Drafts an email I'd actually send."
          "Right more often than a new joiner."
          "If my people spend longer checking its work than doing it themselves, it's dead."
PEOPLE    Ops wiki owner (SOP conflicts) - new, not yet on the stakeholder map
```

### Lens check
| Lens | What I heard |
|---|---|
| Client Lead | Adoption risk is real. Position the copilot as giving analysts their time back, not as headcount reduction. |
| Architect | Gather, ground and draft are the copilot's job. The analyst approves. Allocation breaks fit a rule. |
| Builder | Test on SSI mismatches and on emails with forwarded text. SOP conflicts are a retrieval risk. |
| Platform | Review time counts against the time saved, so measure time saved net of review. |
| Trust and Eval | Pasted instructions in emails mean prompt injection. "Right more often than a new joiner" needs a number. |

---

## Interview 3: Compliance officer

**Stance going in:** gatekeeper. **Stance coming out:** still a gatekeeper. Will approve a draft-and-approve
flow if it has a full audit trail.

### Open
Same purpose and time as before. She asked for the notes to be shared back, and I agreed.

### Walk the case
- Her most recent finding involved an analyst who sent corrected SSI details to a counterparty from a
  personal draft with no second check. The details were right, but there was no record of who approved
  them. "Being right is not the same as being compliant."
- She spends time on audits rebuilding who did what from emails and ticket comments.

### Quantify
| Item | Value | Source |
|---|---|---|
| Outbound counterparty messages with a recorded second check | "Not 100%"; she estimates ~90% | S (last internal audit) |
| Time to answer an audit question on a single break | ~30-45 min of searching | S |
| Policy breaches from unchecked outbound messages, last quarter | 4 | S (compliance log) |
| Autonomous writes to Settlement Core allowed | **0** | S (policy) |

### Constraints
- **Four-eyes on every outbound counterparty message.** No exceptions, including AI-drafted ones.
- **No autonomous writes** to Settlement Core. The daily batch file must be approved by a person.
- SSI data is classified **confidential**. Account numbers must not appear in logs, traces or prompts
  sent outside the approved region.
- Data must stay in the approved AWS region.
- She will need to explain to the regulator why the copilot proposed something. "If it can't show its
  working, it doesn't go live."

### Success and close
- "Show me **every message was approved by a named person** and I'll sign it off."
- "I want to **click a break and see the whole trail**: what it read, what it proposed, who approved."
- "**Zero** unapproved messages. Not 'nearly zero'."
- "Every proposal should **cite the SOP** it followed."

**Playback (agreed):** You will accept a copilot that drafts and proposes, provided every outbound message
and every write is approved by a named person. Every proposal must cite its SOP and be traceable end to
end, and no confidential SSI data may leak into logs.

### Notes by bucket
```
FACTS     Four-eyes required on all outbound counterparty messages (S, policy)
          No autonomous writes to Settlement Core (S, policy)
          SSI data classified confidential; data stays in region (S, policy)
          4 unchecked-message breaches last quarter (S, compliance log)
ASSUMED   ~90% of outbound messages have a recorded second check today (A, from audit estimate)
          Audit reconstruction ~30-45 min per break (S, needs sample)
UNKNOWN   Which regulator rules apply to AI-drafted messages -> compliance + legal
          Retention period for the audit trail               -> compliance
QUOTES    "Being right is not the same as being compliant."
          "Every message was approved by a named person."
          "Zero unapproved messages. Not 'nearly zero'."
          "If it can't show its working, it doesn't go live."
PEOPLE    Legal counsel (AI rules), Information security (data classification) - later interviews
```

### Lens check
| Lens | What I heard |
|---|---|
| Client Lead | She is the gatekeeper. The audit trail is her yes. |
| Architect | The human approval step before any message or write is non-negotiable. The audit log is a first-class component. |
| Builder | Proposals must carry citations. Redact account numbers before logging. |
| Platform | Region lock. Audit-trail retention will drive storage cost. |
| Trust and Eval | Two hard gates: unapproved messages or writes = 0, and account numbers in logs = 0. Citation rate and audit completeness are measurable. |

---

## Synthesis across the three interviews

### Success words heard
These feed directly into the [success criteria sheet](../02-value/README.md).

| Word or phrase | Who said it | Family |
|---|---|---|
| "Halves the time per break" | Head of Ops | Operations |
| "Cuts our fails" | Head of Ops | Outcome |
| "Lower cost per break" (from the brief, confirmed) | Head of Ops | Outcome |
| "No new operational risk" | Head of Ops | Guardrail |
| "Finds the right SOP" | Ops lead | Quality |
| "Drafts an email I'd actually send" | Ops lead | Quality |
| "Right more often than a new joiner" | Ops lead | Quality |
| "Not longer checking its work than doing it" | Ops lead | Operations (net time) |
| "Every message approved by a named person" | Compliance | Hard gate |
| "Zero unapproved messages" | Compliance | Hard gate |
| "See the whole trail" | Compliance | Guardrail |
| "Cite the SOP" | Compliance | Quality |

### Where the stakeholders agree and disagree
- **Agree:** speed matters, and a wrong outbound SSI is the worst case.
- **Tension:** the sponsor wants "full automation", while compliance requires four-eyes on everything.
  The sponsor will accept approval if the time drops, so this is resolved by draft-and-approve.
- **Tension:** the ops lead fears the copilot is a headcount play. This is not a metric, but it is an
  adoption risk for the Day 3 problem statement.

### Open unknowns and owners
| Unknown | Who can answer | Needed for |
|---|---|---|
| Handling time split by break type, and elapsed versus effort | Ticket export (team-time baseline check) | Baseline for minutes per break |
| Share of "routine" breaks | Ops lead, plus ticket tags | Coverage assumption |
| Penalty cost per fail | Finance (new stakeholder) | ROI model (later) |
| Pilot budget cap | Sponsor, after the cost model | Cost target |
| How often SOPs contradict each other | Ops wiki owner (new stakeholder) | Retrieval risk |
| AI-specific regulatory rules and audit retention | Compliance and legal | Guardrails and audit design |

### New stakeholders to add to the map
Finance business partner, Ops wiki owner, and Legal counsel. Information security, the enterprise
architect and the core system owner are already planned for later interviews.
