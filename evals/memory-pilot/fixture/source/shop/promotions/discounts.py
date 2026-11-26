from shop.core.money import money


def discounted(price, percent):
    return money(money(price) * (1 - money(percent) / 100))
