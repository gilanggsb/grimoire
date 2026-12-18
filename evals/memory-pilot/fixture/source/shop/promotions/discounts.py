from shop.platform.ledger.precision import settle


def discounted(price, percent):
    return settle(settle(price) * (1 - settle(percent) / 100))
