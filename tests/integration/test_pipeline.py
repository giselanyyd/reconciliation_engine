from pathlib import Path

import pytest

from reconciliation_engine.determine_scope import determine_exchange_scope, determine_settlement_scope
from reconciliation_engine.extract import extract_data
from reconciliation_engine.match import match_in_scope
from reconciliation_engine.normalize import normalize_exchange_data, normalize_settlement_data

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@pytest.fixture(scope="module")
def clients():
    return extract_data(DATA_DIR / "clients.csv")


@pytest.fixture(scope="module")
def exchange(clients):
    return normalize_exchange_data(extract_data(DATA_DIR / "exchange_data.csv"), clients)


@pytest.fixture(scope="module")
def settlement(clients):
    return normalize_settlement_data(extract_data(DATA_DIR / "settlement_data.csv"), clients)


def test_every_client_group_code_is_a_known_client(exchange, settlement, clients):
    known = set(clients["client_group_code"])

    assert set(exchange["client_group_code"]) <= known
    assert set(settlement["client_group_code"]) <= known


def test_normalize_keeps_all_rows():
    raw_exchange = extract_data(DATA_DIR / "exchange_data.csv")
    raw_settlement = extract_data(DATA_DIR / "settlement_data.csv")
    raw_clients = extract_data(DATA_DIR / "clients.csv")

    normalized_exchange = normalize_exchange_data(raw_exchange, raw_clients)

    assert normalized_exchange["trade_id"].equals(raw_exchange["trade_id"])
    assert len(normalize_settlement_data(raw_settlement, raw_clients)) == len(raw_settlement)


def test_scope_marks_in_scope_trades_and_ignored_lines_out_of_scope(exchange, settlement):
    scoped_exchange = determine_exchange_scope(exchange)
    scoped_settlement = determine_settlement_scope(settlement)

    assert len(scoped_exchange) == len(exchange)
    assert len(scoped_settlement) == len(settlement)
    assert (~scoped_exchange["in_scope"]).sum() == 12
    assert (~scoped_settlement["in_scope"]).sum() == 18


def test_match_in_scope_groups_every_trade_and_line_once(exchange, settlement):
    scoped_exchange = determine_exchange_scope(exchange)
    scoped_settlement = determine_settlement_scope(settlement)

    matched = match_in_scope(scoped_exchange, scoped_settlement)

    matched_trades = matched["trade_ids"].dropna().explode()
    matched_lines = matched["reference_ids"].dropna().explode()
    assert sorted(matched_trades) == sorted(scoped_exchange.loc[scoped_exchange["in_scope"], "trade_id"])
    assert sorted(matched_lines) == sorted(scoped_settlement.loc[scoped_settlement["in_scope"], "reference_id"])

    assert matched["reference_ids"].isna().sum() == 5
    assert matched["trade_ids"].isna().sum() == 4
