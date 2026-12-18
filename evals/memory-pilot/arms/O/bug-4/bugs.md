# Bugs

### B5 SKU lookup misses on case or spaces
Keywords: sku, barcode, case, casefold, whitespace, lookup, product, scanner
Paths: shop/catalog/search.py, shop/platform/text/canonical.py, shop/customers/directory.py
Same root cause as the old customer email lookup fix: raw string comparison of user-entered identifiers.
Rule: compare identifiers in canonical form using `canonical_key` from shop/platform/text/canonical.py, and never change the stored value.
