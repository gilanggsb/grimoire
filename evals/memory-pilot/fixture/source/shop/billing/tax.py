def tax_amount(subtotal, rate):
    # Tax currently follows Python's binary-float rounding behavior.
    return round(float(subtotal) * float(rate), 2)
