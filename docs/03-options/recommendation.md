# Recommendation (increment 1.8)

> Uses the Day 5 template. The evidence is in the [options matrix](options-matrix.md),
> [spike log](spike-log.md) and [spectrum scan](solution-spectrum-scan.md). The project is synthetic.

```
PREFERRED   B. Deterministic workflow with named-analyst approval
            Weighted total 3.85, against A at 3.80 and C at 2.75 (locked weights:
            fit 30, cost 15, feasibility 15, adoption 15, security 25).
            A and B are effectively tied on the total. B is preferred because it is
            the only option that clears the Day 2 floor screen at the lowest rung.

BECAUSE     1. It reaches the outcome the sponsor is buying. SC-01 goes from 22 to 14.2
               min per break at 60% coverage, past the floor of 16, and to 10.75 min at
               75% coverage, meeting the target of 11. Option A can at best reach ~17 min,
               below the "least worth shipping" line. (Gap table, worked numbers)
            2. It is safe by construction. Approval by a named analyst is a fixed step,
               so unapproved messages or writes = 0 (SC-10) does not depend on a model's
               choices. Injected email text can affect only a draft that a person
               reviews, never which tools run (spike: injection steered even a rule).
            3. It costs least to run and fits the program. Run cost is Rs 1.44 per break
               variable (Rs 4.66 all-in desk-wide), below A (Rs 2.39) and C (Rs 6.57),
               at list prices (cost-model.md). The fixed graph already exists in the
               repo, and the approval, lookup, audit and batch-file layer it needs is
               the same as option C's.

RISKS       - Coverage on messy emails (SC-08) is unproven. Check: Bedrock classify and
              extract spike on email and edge tickets (spike log, Run 2).
            - Review time may exceed 9 min if drafts are weak (A3). Check: timed review
              in the Sprint 2 demo.
            - Compliance may not accept the analyst's approval as the four-eyes check
              (A7), which would bring SC-01 down to the 16-min floor. Check: ask the
              compliance officer before design freeze.
            - Run costs use real list prices and measured prompt sizes, but output
              tokens and the tokenizer factor are assumed, and build costs are
              assumed. Check: the Bedrock spike usage counts and saved calculator
              estimates (cost-model.md, open items).

CHOOSE A    if a priority changes: the sponsor weights cost or security above fit
            (cost-heavy 20/35/15/15/15 or security-heavy 20/10/15/15/40 both put A
            first), and accepts SOP Q&A with citations as the pilot outcome instead of
            halving the time per break.

CHOOSE B    (stays preferred) unless a fact changes. If the timed sample shows SOP
            search is >= 6 min of effort (not ~5), A could reach the SC-01 floor and
            the A-against-B tie must be re-scored. If the Run 2 spike and golden set
            show B's coverage of in-scope breaks below the 50% floor (SC-08) because
            emails are too messy, while a tool loop reaches >= 70%, move the email-heavy
            breaks to C.

CHOOSE C    if a constraint changes: if AgentCore is on the approved platform list
            AND the red-team (3.8) closes the injection gaps on tool choice, C's
            security score rises to >= 4 and the bounded loop can be added for email
            threads only. If AgentCore is not approved, C is out and B runs on Step
            Functions or a fixed graph on approved compute.

MATRIX      Scores, weights, evidence and sensitivity: options-matrix.md section 3
            (cells), section 4 (7 weight sets) and section 5 (floor screen).
```

## Three-minute pitch (Day 5, five beats)

1. **The answer:** option B, a fixed workflow that prepares each break and has a named analyst approve
   every action.
2. **Why:** it is the only option that halves the time per break without giving the model control of what
   happens next.
3. **Evidence:** 22 → 14.2 min at 60% coverage and 10.75 at 75%. The run cost is about ₹1.44 a break, at AWS list prices. A
   keyword-rule spike gets only 68%, so the model does one job, reading, inside fixed steps.
4. **Risks:** coverage on messy emails, review time, whether compliance accepts the analyst as the second
   pair of eyes, and the cost estimates.
5. **What changes it:** if cost or security become the overriding priority, choose A. If messy emails
   defeat a fixed path, add a bounded agent for those breaks only. If AgentCore isn't approved, use the same
   design on Step Functions.
