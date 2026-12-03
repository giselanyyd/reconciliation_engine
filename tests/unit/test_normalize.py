import pandas as pd
import pytest

from reconciliation_engine.exceptions import ReferenceDataError
from reconciliation_engine.normalize import normalize_exchange_data, normalize_settlement_data


def make_trades(rows):
    return pd.DataFrame(rows, columns=["trade_id", "account", "exchange", "product_code"])


CLIENTS = pd.DataFrame(
    {
        "client_group_code": ["PUK0023", "PUS0031", "PUK0057", "PUK0011", "PUS0042"],
        "client_name": ["Birchwood", "Cedar Point", "Elm Street", "Alder", "Dunmore"],
        "entity": ["PUK", "PUS", "PUK", "PUK", "PUS"],
    }
)


DUPLICATE_CLIENTS = pd.DataFrame(
    {
        "client_group_code": ["PUK0023", "PUK0023"],
        "client_name": ["Birchwood", "Birchwood Ltd"],
        "entity": ["PUK", "PUK"],
    }
)


def test_normalize_settlement_data():
    settlement = pd.DataFrame({"call_put": [None, "C", "P"], "client_group_code": ["PUK0023", "PUS0031", "PUK0057"]})

    result = normalize_settlement_data(settlement, CLIENTS)

    assert list(result["call_put_norm"]) == ["F", "C", "P"]
    assert list(result["client_name"]) == ["Birchwood", "Cedar Point", "Elm Street"]
    assert list(result["entity"]) == ["PUK", "PUS", "PUK"]
    assert pd.isna(result.loc[0, "call_put"])
    assert result.loc[1, "call_put"] == "C"
    assert result.loc[2, "call_put"] == "P"
    

def test_normalize_settlement_data_rejects_duplicate_client():
    settlement = pd.DataFrame({"call_put": ["C"], "client_group_code": ["PUK0023"]})

    with pytest.raises(ReferenceDataError, match="clients"):
        normalize_settlement_data(settlement, DUPLICATE_CLIENTS)


def test_normalize_exchange_data():
    exchange = pd.DataFrame(
        {
            "account": ["PUK 0023KWB003", "PUS 0031KWB002", "PUK 0057KWB002"],
            "exchange": ["CME", "ICE", "EUREX"],
            "product_code": ["SR3", "ERB", "FGBL"],
        }
    )

    result = normalize_exchange_data(exchange, CLIENTS)

    assert list(result["client_group_code"]) == ["PUK0023", "PUS0031", "PUK0057"]
    assert list(result["client_name"]) == ["Birchwood", "Cedar Point", "Elm Street"]
    assert list(result["entity"]) == ["PUK", "PUS", "PUK"]
    assert list(result["settlement_exchange_code"]) == ["XCME", "IFLL", "XEUR"]
    assert list(result["settlement_contract_code"]) == ["SR3", "I", "FGBL"]
    assert list(result["account"]) == ["PUK 0023KWB003", "PUS 0031KWB002", "PUK 0057KWB002"]
    assert list(result["exchange"]) == ["CME", "ICE", "EUREX"]
    assert list(result["product_code"]) == ["SR3", "ERB", "FGBL"]


def test_normalize_exchange_data_when_product_code_does_not_match_exchange():
    trades = make_trades([("ET00001", "PUK 0023LNQ001", "ICE", "SR3")])

    result = normalize_exchange_data(trades, CLIENTS)

    assert pd.isna(result.loc[0, "settlement_exchange_code"])
    assert pd.isna(result.loc[0, "settlement_contract_code"])


def test_normalize_exchange_data_does_not_lose_or_duplicate_trades():
    trades = make_trades(
        [
            ("ET00001", "PUK 0023LNQ001", "ICE", "ERB"),
            ("ET00002", "PUS 0031KWB002", "CME", "SR3"),
            ("ET00003", "PUK 0011MRX001", "CME", "UNKNOWN"),
            ("ET00004", "PUS 0042KWB002", "EUREX", "FGBL"),
        ]
    )

    result = normalize_exchange_data(trades, CLIENTS)

    assert list(result["trade_id"]) == ["ET00001", "ET00002", "ET00003", "ET00004"]
    assert result.loc[0, "account"] == "PUK 0023LNQ001"
    assert result.loc[0, "exchange"] == "ICE"
    assert result.loc[0, "product_code"] == "ERB"


def test_normalize_exchange_data_keeps_trade_with_unknown_client():
    trades = make_trades([("ET00001", "PUK 9999ABC001", "CME", "SR3")])

    result = normalize_exchange_data(trades, CLIENTS)

    assert list(result["trade_id"]) == ["ET00001"]
    assert pd.isna(result.loc[0, "client_name"])


def test_normalize_exchange_data_rejects_duplicate_client():
    trades = make_trades([("ET00001", "PUK 0023LNQ001", "CME", "SR3")])

    with pytest.raises(ReferenceDataError, match="clients"):
        normalize_exchange_data(trades, DUPLICATE_CLIENTS)
