import pandas as pd

def extract_data(file_path):
    try:
        return extract_csv(file_path)
    except Exception as e:
        raise Exception(f"Error extracting data from {file_path}: {e}")

def extract_csv(file_path):
    return pd.read_csv(file_path)
