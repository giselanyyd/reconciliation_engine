import pandas as pd
import pytest

from reconciliation_engine.normalize import normalize_exchange_data, normalize_settlement_data


def make_trades(rows):
    return pd.DataFrame(rows, columns=["trade_id", "account", "exchange", "product_code"])


def test_normalize_settlement_data():
    settlement = pd.DataFrame({"call_put": [None, "C", "P"]})

    result = normalize_settlement_data(settlement)

    assert list(result["call_put_norm"]) == ["F", "C", "P"]
    assert pd.isna(result.loc[0, "call_put"])
    assert result.loc[1, "call_put"] == "C"
    assert result.loc[2, "call_put"] == "P"


@pytest.mark.parametrize(
    "account, expected",
    [
        ("PUK 0023LNQ001", "PUK0023"),
        ("PUS 0031KWB002", "PUS0031"),
        ("PUK 0057MRX002", "PUK0057"),
    ],
)
def test_normalize_exchange_data_client_group_code(account, expected):
    trades = make_trades([("ET00001", account, "CME", "SR3")])

    result = normalize_exchange_data(trades)

    assert result.loc[0, "client_group_code"] == expected


@pytest.mark.parametrize(
    "exchange, product_code, settlement_exchange_code, settlement_contract_code",
    [
        ("CME", "SR3", "XCME", "SR3"),
        ("ICE", "ERB", "IFLL", "I"),
        ("EUREX", "FGBL", "XEUR", "FGBL"),
    ],
)
def test_normalize_exchange_data_product_mapping(
    exchange, product_code, settlement_exchange_code, settlement_contract_code
):
    trades = make_trades([("ET00001", "PUK 0023LNQ001", exchange, product_code)])

    result = normalize_exchange_data(trades)

    assert result.loc[0, "settlement_exchange_code"] == settlement_exchange_code
    assert result.loc[0, "settlement_contract_code"] == settlement_contract_code


def test_normalize_exchange_data_when_product_code_does_not_match_exchange():
    trades = make_trades([("ET00001", "PUK 0023LNQ001", "ICE", "SR3")])

    result = normalize_exchange_data(trades)

    assert pd.isna(result.loc[0, "settlement_exchange_code"])
    assert pd.isna(result.loc[0, "settlement_contract_code"])


def test_normalize_exchange_data_does_not_loose_or_duplicate_trades():
    trades = make_trades(
        [
            ("ET00001", "PUK 0023LNQ001", "ICE", "ERB"),
            ("ET00002", "PUS 0031KWB002", "CME", "SR3"),
            ("ET00003", "PUK 0011MRX001", "CME", "UNKNOWN"),
            ("ET00004", "PUS 0042KWB002", "EUREX", "FGBL"),
        ]
    )

    result = normalize_exchange_data(trades)

    assert list(result["trade_id"]) == ["ET00001", "ET00002", "ET00003", "ET00004"]
    assert result.loc[0, "account"] == "PUK 0023LNQ001"
    assert result.loc[0, "exchange"] == "ICE"
    assert result.loc[0, "product_code"] == "ERB"
