import pandas as pd

MATCH_KEY = [
    "trade_date",
    "client_group_code",
    "settlement_exchange_code",
    "settlement_contract_code",
    "contract_month",
    "contract_year",
    "call_put_norm",
    "strike",
]


def match_in_scope(exchange, settlement):
    exchanges = exchange[exchange["in_scope"]].rename(columns={"call_put": "call_put_norm"})
    settlements = settlement[settlement["in_scope"]]

    trade_totals = exchanges.groupby(MATCH_KEY, dropna=False).agg(
        trade_ids=("trade_id", list),
        expected_volume=("volume", "sum"),
        expected_amount=("revenue_gross", "sum"),
    )

    line_totals = settlements.groupby(MATCH_KEY, dropna=False).agg(
        reference_ids=("reference_id", list),
        claimed_volume=("volume", "sum"),
        claimed_amount=("give_up_amount", "sum"),
        any_rejected=("payer_state", contains_rejected),
    )
    return trade_totals.join(line_totals, how="outer").reset_index()


def contains_rejected(payer_states):
    return (payer_states == "Rejected").any()
