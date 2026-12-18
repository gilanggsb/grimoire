def products_in_category(products, category):
    return [product for product in products if getattr(product, "category", None) == category]
