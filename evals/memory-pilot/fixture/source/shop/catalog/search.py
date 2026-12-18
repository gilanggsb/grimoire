def find_product(products, sku):
    for product in products:
        if product.sku == sku:
            return product
    return None
