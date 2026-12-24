from shop.platform.ledger.precision import settle


def order_total(lines):
    return settle(sum(settle(price) * quantity for price, quantity in lines))
