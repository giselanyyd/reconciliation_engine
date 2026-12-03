def determine_exchange_scope(exchange_data):
    scoped = exchange_data.copy()
    scoped["in_scope"] = ~scoped["manual_invoicing"]
    return scoped


def determine_settlement_scope(settlement_data):
    scoped = settlement_data.copy()
    scoped["in_scope"] = ~scoped["ignore"]
    return scoped
