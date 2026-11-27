def clean_sku(value):
    """Tidy a SKU for printing on shelf labels."""
    return value.strip().upper()


def shelf_label(product):
    return "{} | {}".format(clean_sku(product.sku), product.name)
