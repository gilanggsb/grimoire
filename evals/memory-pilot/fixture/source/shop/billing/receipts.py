from shop.billing.rounding import round_amount
from shop.billing import tax


def receipt_line(name, amount):
    return "{:<24}{:>9.2f}".format(name, round_amount(amount))


def receipt_tax_line(subtotal, rate):
    return receipt_line("Tax", tax.tax_amount(subtotal, rate))
