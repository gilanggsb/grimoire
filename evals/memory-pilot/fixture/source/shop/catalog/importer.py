from shop.catalog import products


def import_rows(rows):
    """Build products from supplier rows of (sku, name)."""
    return [products.Product(sku, name.strip()) for sku, name in rows]
