import pandas as pd

from reconciliation_engine.determine_scope import determine_exchange_scope, determine_settlement_scope


def test_determine_exchange_scope():
    exchange = pd.DataFrame({"trade_id": ["ET00001", "ET00002"], "manual_invoicing": [False, True]})

    result = determine_exchange_scope(exchange)

    assert list(result["trade_id"]) == ["ET00001", "ET00002"]
    assert list(result["in_scope"]) == [True, False]
    assert list(result["manual_invoicing"]) == [False, True]
    assert "in_scope" not in exchange.columns


def test_determine_settlement_scope():
    settlement = pd.DataFrame({"reference_id": ["ATL1", "ATL2"], "ignore": [False, True]})

    result = determine_settlement_scope(settlement)

    assert list(result["reference_id"]) == ["ATL1", "ATL2"]
    assert list(result["in_scope"]) == [True, False]
    assert list(result["ignore"]) == [False, True]
    assert "in_scope" not in settlement.columns
