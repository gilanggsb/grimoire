from shop.core.money import money


def refund_amount(line_amounts):
    return money(sum(money(value) for value in line_amounts))
