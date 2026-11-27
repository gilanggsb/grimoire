# Bugs

### B5 SKU lookup misses on case or spaces
Keywords: sku, barcode, case, casefold, whitespace, lookup, product, scanner
Paths: shop/catalog/search.py, shop/core/text.py, shop/customers/directory.py
Same root cause as the old customer email lookup fix: raw string comparison of user-entered identifiers.
Rule: compare identifiers in canonical form using `identifier` from shop/core/text.py, and never change the stored value.
