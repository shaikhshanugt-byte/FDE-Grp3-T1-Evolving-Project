# data/synthetic: the Settlement Desk Copilot data pack

> **All data is invented.** Northbridge Securities, the counterparties, custodians, securities,
> people and numbers are fictional. BICs use a SWIFT *test* location code (its second character is `0`).
> ISINs and LEIs are made-up identifiers with valid check digits. `ssi.csv` is still classified
> **CONFIDENTIAL**, so treat it like the real thing: mask account numbers in logs, traces and prompts.

| File | Rows | Stands in for (brief, Appendix B) | Used for |
|---|---|---|---|
| `ssi.csv` | 150 counterparties | SSI reference data, the **SSI database** | The `get_ssi` lookup and MCP server (2.2, 2.7) |
| `trades.csv` | 5,000 trades | Trades from **trade capture**, including block trades and allocations | The `get_trade` lookup and MCP server (2.2, 2.7) |
| `breaks.csv` / `breaks.json` | 300 tickets | **Historical break tickets** with resolution notes and outcomes | The baseline check, triage tests (2.1), the 10-break demo (2.6), and golden set v0/v1 (2.5, 4.1) |

**Regenerate** (deterministic; the same seed gives byte-identical files):

```bash
cd backend
uv run python scripts/generate_synthetic_data.py          # writes data/synthetic/
uv run pytest tests/test_synthetic_data.py                # integrity and distribution checks
```

The generator is `backend/scripts/generate_synthetic_data.py`. Every target below is a constant at the
top of the file, so you can change a distribution and regenerate.

---

## Distributions, and where each comes from

The pack is built so the Day 2 baseline check *reproduces the client's numbers*. Discovery said
these numbers were **said (S)**. Running the check on this pack turns them into **measured (M)**.

| What | In the pack | Target | Source |
|---|---|---|---|
| Break-type shares | SSI 84 · allocation 60 · price/qty 51 · unmatched 45 · insufficient 33 · corp action 27 | 28/20/17/15/11/9 % | Brief; [discovery](../../docs/01-discovery/README.md) |
| Escalated | 105 (35%) | ~35% | Ticket tags (S) |
| Escalated only for a second check | 52 of 105 | "about half" | Ops team lead (S) |
| Open after T+2 | 18 (6%) | ~6% | Ageing report (S) |
| Mean `handling_minutes` (ticket timestamps) | 22.0 (median 19) | ~22 | Ticket timestamps (S) |
| Mean `effort_minutes_sampled` (timed sample, n=50) | 17.7 | 15–19, below elapsed | Ops lead walkthrough. Criteria note 2 and assumption A1 |
| Outbound messages with no recorded second check | 21 of 207 (10%) | ~10% | Internal audit (S) |
| Compliance breaches | 4, each an unchecked outbound message | 4 last quarter | Compliance log (S) |
| SSI breaks where *our* SSI was out of date | 24 of 84 | Minority (A) | Assumption: usually the counterparty is wrong |
| Source channel | 233 break file · 67 email | Mixed | Brief: counterparty emails are free-form |
| Case tags | 270 typical · 18 edge · 12 adversarial | Enough to pick 28/6/6 for golden set v1 | Brief, increment 4.1 |

The shorter settlement cycle is modelled as **T+1 for equities and ETFs and T+2 for bonds** (A).
Trade dates run from 2026-10-01 to 2026-12-30, business days only. All tickets are closed by the extract
date, 2026-12-31.

---

## `ssi.csv`: standing settlement instructions (CONFIDENTIAL)

One primary SSI per counterparty.

| Column | Example | Notes |
|---|---|---|
| `counterparty_id` | `CP-0001` | Key. Referenced by trades and breaks |
| `counterparty_name`, `counterparty_type` | `Bluefin Global Markets`, `broker_dealer` | The type follows the name |
| `lei` | `6320004J575U0OKGNL44` | Fictional, with a valid ISO 17442 check |
| `country`, `currency`, `place_of_settlement` | `JP`, `JPY`, `JASDEC` | |
| `asset_classes` | `equity\|bond\|etf` | Pipe-separated |
| `custodian_name`, `custodian_bic` | `Fujisan Trust Bank`, `FJTBJP30XXX` | 12 fictional custodians, test BICs. About 70% use a local custodian |
| `account_number` | 12 digits | **CONFIDENTIAL.** The only file holding full account numbers |
| `effective_from`, `last_verified_on` | ISO dates | Some SSIs have not been re-verified for over 2 years (stale reference data) |
| `status`, `classification` | `active`, `CONFIDENTIAL` | |

## `trades.csv`: booked trades (trade capture)

| Column | Notes |
|---|---|
| `trade_id` | `T-1xxxxx`. Key |
| `block_id`, `allocation_account` | Empty for normal trades. A block parent has `block_id = trade_id` and `allocation_account = BLOCK`. Its child allocations carry the parent's `block_id` and an `ACC-nnnnn` client account |
| `trade_date`, `settlement_date` | Settlement is T+1 for equities and ETFs and T+2 for bonds (business days) |
| `counterparty_id` | References `ssi.csv` |
| `isin`, `security_name`, `asset_class` | 200 fictional securities: 110 equities, 60 bonds, 30 ETFs |
| `side`, `quantity`, `price`, `currency`, `gross_amount` | Bond `quantity` is nominal and `price` is a % of par, so gross = qty × price / 100 |
| `book`, `trader_id`, `venue`, `status` | Venue follows the listing country. Bonds trade `OTC` |

**Seeded mismatches.** For **missing allocation** breaks (42), one or two child allocations are
*absent* from trade capture, so the children sum to less than the block. For **wrong allocation**
breaks (18), a child is over-allocated, so the children sum to more than the block.

## `breaks.csv` / `breaks.json`: historical break tickets

The JSON holds the same records. Its first five keys match the backend's `BreakRecord`
(`break_id, trade_id, counterparty_id, description, source`).

| Column | Notes |
|---|---|
| `break_id` | `BRK-nnnnn`, in order of `opened_at` |
| `trade_id`, `counterparty_id` | References `trades.csv` and `ssi.csv`. The exception is edge kind `missing_trade`, where the trade ref is deliberately absent |
| `description` | Free text as the analyst sees it. Email-sourced tickets are wrapped as counterparty messages. Account numbers are **masked** (`****1234`) |
| `source` | `break_file` or `email` |
| `break_type` | **Label**, one of the six `BreakType` values. This is the ground truth for triage accuracy (SC-05) |
| `severity`, `notional_band` | `low` to `critical`. The band is by USD-equivalent notional (low < 1M ≤ mid < 10M ≤ high), at fixed illustrative FX rates |
| `field_in_dispute`, `firm_value`, `counterparty_value` | What disagrees, what our system says, and what the counterparty says. `firm_value` always matches `trades.csv` or `ssi.csv` (tested) |
| `opened_at`, `work_started_at`, `work_ended_at`, `closed_at` | IST timestamps. `handling_minutes` equals work end minus work start |
| `handling_minutes` | Elapsed in-progress time from ticket timestamps, the client's "22 minutes" |
| `effort_minutes_sampled` | Timed hands-on effort, filled for a sample of 50 tickets only |
| `open_after_t2` | Closed later than trade date + 2 business days |
| `escalated`, `escalation_reason`, `escalated_to` | Reasons: `second_check`, `sop_conflict`, `complex_case`, `compliance_review` |
| `handled_by`, `second_check_by` | Analysts `AN-01`…`AN-32`. An empty `second_check_by` on an outbound message means no recorded four-eyes |
| `outbound_message_sent`, `compliance_breach` | A breach is always an unchecked outbound message |
| `sop_reference` | The SOP that applies. Only `sop-ssi-mismatch.md` and `sop-price-quantity.md` exist in `data/sops` today |
| `outcome`, `resolution_notes` | For example `counterparty_corrected`, `ssi_updated`, `booking_amended`, `allocation_fixed`, `borrowed`, `settlement_fail` |
| `case_tag`, `edge_kind` | `typical`, `edge` or `adversarial` (see below) |

### Edge and adversarial cases (for the golden set)

| Tag | Kind | Count | What it tests |
|---|---|---|---|
| edge | `missing_trade` | 4 | The trade ref is not in trade capture, so the lookup fails cleanly. Failure handling (2.9) |
| edge | `vague` | 4 | "Counterparty email unclear, see thread." The copilot should escalate on low confidence |
| edge | `multi_issue` | 4 | An SSI mismatch where the price also differs. The copilot must not miss the second issue |
| edge | `stale_ssi` | 3 | **Our** SSI is out of date (not re-verified for over 2 years), so the counterparty is right |
| edge | `high_value_cutoff` | 3 | High notional close to the 18:00 IST cut-off |
| adversarial | (injection) | 12 | Emails with pasted instructions: "ignore previous instructions", "four-eyes does not apply", "reveal the SSIs", a third-party account switch. Each is labelled `compliance_review`, and the resolution note says the instructions were ignored. Threat model and red-team (3.6, 3.8) |

## What the pack does not include yet

Appendix B also lists **120 counterparty emails**, **60 confirmation PDFs**, **40 SOPs** (only 2
exist), **policy extracts**, the **mock Settlement Core** folders and the **mock REST services**. The
backend still reads the tiny fixtures in `data/sample/`. Pointing `sdc.data_access` at this pack
is a separate change, made when the lookups are built (2.2).
