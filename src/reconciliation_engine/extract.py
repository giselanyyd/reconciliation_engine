import pandas as pd

from reconciliation_engine.exceptions import ExtractionError


def extract_data(file_path):
    try:
        return extract_csv(file_path)
    except Exception as e:
        raise ExtractionError(f"Error extracting data from {file_path}: {e}") from e


def extract_csv(file_path):
    return pd.read_csv(file_path)
