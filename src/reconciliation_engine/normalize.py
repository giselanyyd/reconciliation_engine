import pandas as pd

PRODUCT_MAPPING = pd.DataFrame(
    [
        ("CME",   "SR3",  "XCME", "SR3"),
        ("ICE",   "ERB",  "IFLL", "I"),
        ("EUREX", "FGBL", "XEUR", "FGBL"),
    ],
    columns=["exchange", "product_code", "settlement_exchange_code", "settlement_contract_code"],
)


def normalize_settlement_data(data):
    normalized = data.copy()
    normalized["call_put_norm"] = normalized["call_put"].fillna("F")
    return normalized


def normalize_exchange_data(data):
    normalized = data.copy()
    normalized["client_group_code"] = normalized["account"].str.replace(" ", "").str[:7]
    normalized = normalized.merge(PRODUCT_MAPPING, on=["exchange", "product_code"], how="left")

    return normalized
