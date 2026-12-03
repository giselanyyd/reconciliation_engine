from pathlib import Path

from reconciliation_engine.extract import extract_data
from reconciliation_engine.normalize import normalize_exchange_data
from reconciliation_engine.normalize import normalize_settlement_data

def main():

    project_root = Path(__file__).resolve().parents[2]
    data_dir = project_root / "data"
    
    exchange_data = extract_data(data_dir / "exchange_data.csv")
    exchange_data = normalize_exchange_data(exchange_data)
    print(exchange_data)
    
    settlement_data = extract_data(data_dir / "settlement_data.csv")
    settlement_data = normalize_settlement_data(settlement_data)
    print(settlement_data)


if __name__ == "__main__":
    main()
