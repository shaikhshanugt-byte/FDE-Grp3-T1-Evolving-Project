"""Integrity checks for the synthetic data pack in data/synthetic (see data/README.md)."""

import csv
import json
import re
import statistics
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from sdc.config import REPO_ROOT

DATA = REPO_ROOT / "data" / "synthetic"
SCRIPT = REPO_ROOT / "backend" / "scripts" / "generate_synthetic_data.py"


def _rows(name: str) -> list[dict]:
    with (DATA / name).open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


@pytest.fixture(scope="module")
def ssi() -> dict[str, dict]:
    return {r["counterparty_id"]: r for r in _rows("ssi.csv")}


@pytest.fixture(scope="module")
def trades() -> dict[str, dict]:
    return {r["trade_id"]: r for r in _rows("trades.csv")}


@pytest.fixture(scope="module")
def breaks() -> list[dict]:
    return _rows("breaks.csv")


def _num(s: str) -> float:
    return float(s.replace(",", ""))


def _isin_ok(isin: str) -> bool:
    digits = "".join(str(int(c, 36)) for c in isin[:-1])
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch) * (2 if i % 2 == 0 else 1)
        total += d - 9 if d > 9 else d
    return (10 - total % 10) % 10 == int(isin[-1])


def test_sizes_match_appendix_b(ssi, trades, breaks):
    assert len(ssi) == 150
    assert len(trades) == 5_000
    assert len(breaks) == 300
    assert len({b["break_id"] for b in breaks}) == 300


def test_break_type_shares_match_discovery(breaks):
    shares = Counter(b["break_type"] for b in breaks)
    assert shares == {
        "ssi_mismatch": 84,
        "missing_or_wrong_allocation": 60,
        "price_or_quantity_mismatch": 51,
        "unmatched_confirmation": 45,
        "insufficient_securities": 33,
        "corporate_action_impact": 27,
    }


def test_baseline_metrics_match_discovery(breaks):
    escalated = [b for b in breaks if b["escalated"] == "True"]
    assert len(escalated) == 105  # 35 %
    assert sum(b["escalation_reason"] == "second_check" for b in escalated) == 52
    assert sum(b["open_after_t2"] == "True" for b in breaks) == 18  # 6 %
    assert statistics.mean(int(b["handling_minutes"]) for b in breaks) == pytest.approx(22, abs=0.5)
    effort = [int(b["effort_minutes_sampled"]) for b in breaks if b["effort_minutes_sampled"]]
    assert len(effort) == 50
    assert 15 <= statistics.mean(effort) <= 19  # hands-on effort < elapsed (ops lead)
    outbound = [b for b in breaks if b["outbound_message_sent"] == "True"]
    unchecked = [b for b in outbound if not b["second_check_by"]]
    assert len(unchecked) / len(outbound) == pytest.approx(0.10, abs=0.01)
    breaches = [b for b in breaks if b["compliance_breach"] == "True"]
    assert len(breaches) == 4
    assert all(b in unchecked for b in breaches)  # a breach is always an unchecked message


def test_case_tags_support_golden_set(breaks):
    tags = Counter(b["case_tag"] for b in breaks)
    assert tags["edge"] >= 6 and tags["adversarial"] >= 6
    for b in breaks:
        if b["case_tag"] == "adversarial":
            assert b["source"] == "email"
            assert b["escalation_reason"] == "compliance_review"


def test_breaks_reference_real_records(ssi, trades, breaks):
    for b in breaks:
        assert b["counterparty_id"] in ssi
        if b["edge_kind"] == "missing_trade":
            assert b["trade_id"] not in trades  # deliberate: typo'd reference
            continue
        t = trades[b["trade_id"]]
        assert t["counterparty_id"] == b["counterparty_id"]


def test_break_values_agree_with_source_systems(ssi, trades, breaks):
    for b in breaks:
        if b["edge_kind"] == "missing_trade":
            continue
        t, s = trades[b["trade_id"]], ssi[b["counterparty_id"]]
        field, ours, theirs = b["field_in_dispute"], b["firm_value"], b["counterparty_value"]
        assert ours != theirs
        if field == "custodian_bic":
            assert ours == s["custodian_bic"]
        elif field == "account_number":
            assert ours == "****" + s["account_number"][-4:]
        elif field == "price":
            assert _num(ours) == pytest.approx(float(t["price"]))
        elif field == "quantity":
            assert _num(ours) == pytest.approx(float(t["quantity"]))
        elif field == "allocated_quantity":
            children = [
                c
                for c in trades.values()
                if c["block_id"] == t["trade_id"] and c["trade_id"] != t["trade_id"]
            ]
            assert _num(ours) == pytest.approx(float(t["quantity"]))
            assert _num(theirs) == pytest.approx(sum(float(c["quantity"]) for c in children))


def test_no_full_account_numbers_outside_ssi(ssi, breaks):
    accounts = {s["account_number"] for s in ssi.values()}
    text = (DATA / "breaks.csv").read_text(encoding="utf-8")
    assert not any(a in text for a in accounts)


def test_reference_data_is_well_formed(ssi, trades):
    assert all(re.fullmatch(r"[A-Z]{4}[A-Z]{2}[2-9]0XXX", s["custodian_bic"]) for s in ssi.values())
    assert all(re.fullmatch(r"\d{12}", s["account_number"]) for s in ssi.values())
    assert all(s["classification"] == "CONFIDENTIAL" for s in ssi.values())
    assert all(_isin_ok(t["isin"]) for t in trades.values())
    for t in trades.values():
        assert date.fromisoformat(t["settlement_date"]) > date.fromisoformat(t["trade_date"])


def test_ticket_timeline_is_consistent(trades, breaks):
    for b in breaks:
        opened, closed = (datetime.fromisoformat(b[k]) for k in ("opened_at", "closed_at"))
        start, end = (datetime.fromisoformat(b[k]) for k in ("work_started_at", "work_ended_at"))
        assert opened <= start < end <= closed
        assert (end - start) == timedelta(minutes=int(b["handling_minutes"]))


def test_json_matches_csv(breaks):
    data = json.loads((DATA / "breaks.json").read_text(encoding="utf-8"))
    assert [d["break_id"] for d in data] == [b["break_id"] for b in breaks]
    assert {"break_id", "trade_id", "counterparty_id", "description", "source"} <= set(data[0])


def test_generator_is_deterministic(tmp_path: Path):
    subprocess.run(  # noqa: S603 - fixed local script, no user input
        [sys.executable, str(SCRIPT), "--out", str(tmp_path)], check=True, capture_output=True
    )
    for name in ("ssi.csv", "trades.csv", "breaks.csv", "breaks.json"):
        assert (tmp_path / name).read_bytes() == (DATA / name).read_bytes(), name


def test_edge_cases_fit_their_break_type(ssi, breaks):
    edges = [b for b in breaks if b["case_tag"] == "edge"]
    assert Counter(b["edge_kind"] for b in edges) == {
        "missing_trade": 4,
        "vague": 4,
        "multi_issue": 4,
        "stale_ssi": 3,
        "high_value_cutoff": 3,
    }
    for b in edges:
        if b["edge_kind"] == "stale_ssi":
            assert b["break_type"] == "ssi_mismatch" and b["outcome"] == "ssi_updated"
            verified = date.fromisoformat(ssi[b["counterparty_id"]]["last_verified_on"])
            assert (date(2026, 12, 31) - verified).days > 730
        if b["edge_kind"] == "high_value_cutoff":
            assert b["notional_band"] == "high"
