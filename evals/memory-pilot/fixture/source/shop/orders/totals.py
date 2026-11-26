from shop.core.money import money


def order_total(lines):
    return money(sum(money(price) * quantity for price, quantity in lines))
