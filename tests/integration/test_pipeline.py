from pathlib import Path

import pytest

from reconciliation_engine.extract import extract_data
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
