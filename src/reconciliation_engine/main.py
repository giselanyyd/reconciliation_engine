from pathlib import Path

from reconciliation_engine.extract import extract_data

def main():

    project_root = Path(__file__).resolve().parents[2]
    data_dir = project_root / "data"
    default_data = [
        data_dir / "clients.csv",
        data_dir / "exchange_data.csv",
        data_dir / "settlement_data.csv",
    ]

    for file_path in default_data:
        print(extract_data(file_path))


if __name__ == "__main__":
    main()
