from shop.platform.ledger.precision import settle


def refund_amount(line_amounts):
    return settle(sum(settle(value) for value in line_amounts))
