import pandas as pd

from reconciliation_engine.match import match_in_scope

CONTRACT = {
    "trade_date": "2026-09-01",
    "client_group_code": "PUK0023",
    "settlement_exchange_code": "XCME",
    "settlement_contract_code": "SR3",
    "contract_month": "JUN",
    "contract_year": 2027,
    "strike": 96.25,
}
TRADE_DEFAULTS = {**CONTRACT, "call_put": "C", "in_scope": True}
LINE_DEFAULTS = {**CONTRACT, "call_put_norm": "C", "payer_state": "Approved", "in_scope": True}


def trade(trade_id, volume, revenue_gross, **overrides):
    return {**TRADE_DEFAULTS, "trade_id": trade_id, "volume": volume, "revenue_gross": revenue_gross, **overrides}


def line(reference_id, volume, give_up_amount, **overrides):
    return {**LINE_DEFAULTS, "reference_id": reference_id, "volume": volume, "give_up_amount": give_up_amount, **overrides}


def run_match(trades, lines):
    return match_in_scope(pd.DataFrame(trades), pd.DataFrame(lines))


def test_one_trade_one_line():
    result = run_match(
        trades=[trade("ET00001", 100, 75.0)],
        lines=[line("ATL1", 100, 75.0)],
    )

    assert len(result) == 1
    group = result.iloc[0]
    assert group["trade_ids"] == ["ET00001"]
    assert group["reference_ids"] == ["ATL1"]
    assert group["expected_volume"] == 100
    assert group["claimed_volume"] == 100
    assert group["expected_amount"] == 75.0
    assert group["claimed_amount"] == 75.0
    assert group["any_rejected"] == False


def test_one_trade_split_into_two_lines():
    result = run_match(
        trades=[trade("ET00003", 300, 225.0)],
        lines=[line("ATL3631474632", 150, 112.5), line("ATL3284709770", 150, 112.5)],
    )

    assert len(result) == 1
    group = result.iloc[0]
    assert group["reference_ids"] == ["ATL3631474632", "ATL3284709770"]
    assert group["claimed_volume"] == 300
    assert group["claimed_amount"] == 225.0


def test_three_trades_as_one_line():
    result = run_match(
        trades=[trade("ET00005", 100, 60.0), trade("ET00012", 75, 45.0), trade("ET00014", 25, 15.0)],
        lines=[line("ATL7670150074", 200, 120.0)],
    )

    assert len(result) == 1
    group = result.iloc[0]
    assert group["trade_ids"] == ["ET00005", "ET00012", "ET00014"]
    assert group["expected_volume"] == 200
    assert group["expected_amount"] == 120.0


def test_future_without_strikes():
    result = run_match(
        trades=[trade("ET00001", 150, 52.5, call_put="F", strike=None)],
        lines=[line("ATL1", 150, 52.5, call_put_norm="F", strike=None)],
    )

    assert len(result) == 1
    group = result.iloc[0]
    assert group["trade_ids"] == ["ET00001"]
    assert group["reference_ids"] == ["ATL1"]


def test_trade_without_line_and_line_without_trade_are_kept():
    result = run_match(
        trades=[trade("ET00001", 100, 75.0, strike=96.0)],
        lines=[line("ATL1", 100, 75.0, strike=97.0)],
    )

    trade_only = result[result["reference_ids"].isna()]
    line_only = result[result["trade_ids"].isna()]
    assert list(trade_only["trade_ids"]) == [["ET00001"]]
    assert list(line_only["reference_ids"]) == [["ATL1"]]


def test_different_trade_dates_do_not_match():
    result = run_match(
        trades=[trade("ET00001", 100, 75.0, trade_date="2026-09-30")],
        lines=[line("ATL1", 100, 75.0, trade_date="2026-09-29")],
    )

    assert len(result) == 2


def test_out_of_scope_rows_are_not_matched():
    result = run_match(
        trades=[trade("ET00001", 100, 75.0), trade("ET00002", 50, 37.5, in_scope=False)],
        lines=[line("ATL1", 100, 75.0), line("ATL2", 50, 37.5, in_scope=False)],
    )

    assert len(result) == 1
    group = result.iloc[0]
    assert group["trade_ids"] == ["ET00001"]
    assert group["reference_ids"] == ["ATL1"]


def test_one_rejected_line_marks_the_whole_group_as_rejected():
    result = run_match(
        trades=[trade("ET00001", 300, 225.0)],
        lines=[line("ATL1", 150, 112.5), line("ATL2", 150, 112.5, payer_state="Rejected")],
    )

    assert result.iloc[0]["any_rejected"] == True
