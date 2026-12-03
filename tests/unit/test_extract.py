from textwrap import dedent

import pandas as pd
import pytest
from reconciliation_engine.exceptions import ExtractionError

from reconciliation_engine.extract import extract_data


def write_csv(tmp_path, content):
    file_path = tmp_path / "data.csv"
    file_path.write_text(dedent(content).strip() + "\n", encoding="utf-8")
    return file_path


def test_reads_csv_into_dataframe(tmp_path):
    file_path = write_csv(tmp_path, """
        trade_id,volume
        ET00001,10
        ET00002,25
    """)

    result = extract_data(file_path)

    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == ["trade_id", "volume"]
    assert list(result["trade_id"]) == ["ET00001", "ET00002"]
    assert list(result["volume"]) == [10, 25]


def test_reads_true_false_as_booleans(tmp_path):
    file_path = write_csv(tmp_path, """
        trade_id,manual_invoicing,ignore
        ET00001,false,true
        ET00002,true,false
    """)

    result = extract_data(file_path)

    assert result["manual_invoicing"].dtype == bool
    assert list(result["manual_invoicing"]) == [False, True]
    assert list(result["ignore"]) == [True, False]


def test_empty_cells_are_read_as_missing(tmp_path):
    file_path = write_csv(tmp_path, """
        reference_id,call_put,strike
        ATL1,,
        ATL2,C,96.5
    """)

    result = extract_data(file_path)

    assert pd.isna(result.loc[0, "call_put"])
    assert pd.isna(result.loc[0, "strike"])
    assert result.loc[1, "call_put"] == "C"
    assert result.loc[1, "strike"] == 96.5


def test_missing_file_raises_error_naming_the_file(tmp_path):
    missing = tmp_path / "does_not_exist.csv"

    with pytest.raises(ExtractionError, match="does_not_exist.csv"):
        extract_data(missing)
