# Bugs

### B2 Inventory page one item short
Keywords: inventory, page, pagination, page size, off by one, last item, fewer items
Paths: shop/inventory/listing.py, shop/core/paging.py, shop/returns/listing.py
Same root cause as the old returns paging fix: the slice end was one short.
Rule: page bounds come from the shared paging helper `page_bounds` in shop/core/paging.py, which also validates page and page_size.
