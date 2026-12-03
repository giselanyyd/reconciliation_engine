import pandas as pd

from reconciliation_engine.exceptions import ReferenceDataError

PRODUCT_MAPPING = pd.DataFrame(
    [
        ("CME",   "SR3",  "XCME", "SR3"),
        ("ICE",   "ERB",  "IFLL", "I"),
        ("EUREX", "FGBL", "XEUR", "FGBL"),
    ],
    columns=["exchange", "product_code", "settlement_exchange_code", "settlement_contract_code"],
)


def normalize_settlement_data(settlement_data, clients_data):
    normalized = settlement_data.copy()
    normalized["call_put_norm"] = normalized["call_put"].fillna("F")
    normalized = merge_lookup(normalized, clients_data, on=["client_group_code"], lookup_name="clients")
    return normalized


def normalize_exchange_data(exchange_data, clients_data):
    normalized = exchange_data.copy()
    normalized["client_group_code"] = normalized["account"].str.replace(" ", "").str[:7]
    normalized = merge_lookup(normalized, clients_data, on=["client_group_code"], lookup_name="clients")
    normalized = merge_lookup(normalized, PRODUCT_MAPPING, on=["exchange", "product_code"], lookup_name="PRODUCT_MAPPING")
    return normalized


def merge_lookup(data, lookup, on, lookup_name):
    try:
        return data.merge(lookup, on=on, how="left", validate="many_to_one")
    except pd.errors.MergeError as e:
        raise ReferenceDataError(f"{lookup_name} has duplicate keys for {on}: {e}") from e
