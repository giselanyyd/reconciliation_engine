import sys
from pathlib import Path

from reconciliation_engine.exceptions import ReconciliationError
from reconciliation_engine.extract import extract_data
from reconciliation_engine.normalize import normalize_exchange_data
from reconciliation_engine.normalize import normalize_settlement_data
from reconciliation_engine.determine_scope import determine_exchange_scope
from reconciliation_engine.determine_scope import determine_settlement_scope
from reconciliation_engine.match import match_in_scope


def run_pipeline():
    project_root = Path(__file__).resolve().parents[2]
    data_dir = project_root / "data"

    clients_data = extract_data(data_dir / "clients.csv")

    exchange_data = extract_data(data_dir / "exchange_data.csv")
    exchange_data = normalize_exchange_data(exchange_data, clients_data)
    exchange_data = determine_exchange_scope(exchange_data)

    settlement_data = extract_data(data_dir / "settlement_data.csv")
    settlement_data = normalize_settlement_data(settlement_data, clients_data)
    settlement_data = determine_settlement_scope(settlement_data)

    matched_data = match_in_scope(exchange_data, settlement_data)
    print(matched_data)


def main():
    try:
        run_pipeline()
    except ReconciliationError as e:
        print(f"Reconciliation failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
