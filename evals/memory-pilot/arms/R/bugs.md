# Bugs

### B1 Available stock never negative
Keywords: stock, available, reserved, negative, on hand
Paths: shop/inventory/stock.py
Available stock is clamped at zero when reservations exceed on-hand quantity.
Rule: do not report negative availability.

### B2 Inventory page one item short
Keywords: inventory, page, pagination, page size, off by one, last item, fewer items
Paths: shop/inventory/listing.py, shop/platform/sequences/slicing.py, shop/returns/listing.py
Same root cause as the old returns paging fix: the slice end was one short.
Rule: page bounds come from the shared helper `slice_for_page` in shop/platform/sequences/slicing.py, which also validates page and page_size.

### B3 Tax rounding off by a cent
Keywords: tax, rounding, half-up, float, cents, currency, 1.27, 1.28
Paths: shop/billing/tax.py, shop/platform/ledger/precision.py, shop/billing/refunds.py
Same root cause as the old refund total fix: binary float rounding on money.
Rule: currency rounding goes through the ledger helper `settle` in shop/platform/ledger/precision.py (half-up), never the builtin round. Convert inputs to Decimal through str before multiplying, because a float product loses the tie.

### B4 Order lookup is a linear scan
Keywords: order, lookup, repository, find_order, number
Paths: shop/orders/service.py, shop/orders/repository.py
find_order scans repository.all() and matches the exact order number.
Rule: order numbers are case-sensitive on purpose.

### B5 SKU lookup misses on case or spaces
Keywords: sku, barcode, case, casefold, whitespace, lookup, product, scanner
Paths: shop/catalog/search.py, shop/platform/text/canonical.py, shop/customers/directory.py
Same root cause as the old customer email lookup fix: raw string comparison of user-entered identifiers.
Rule: compare identifiers in canonical form using `canonical_key` from shop/platform/text/canonical.py, and never change the stored value.

### B6 Order total sums per line
Keywords: order, total, lines, quantity, price, sum
Paths: shop/orders/totals.py
order_total converts each line price with the currency helper and multiplies by quantity before summing.
Rule: totals are Decimal values, not cents.

### B7 Naive and aware timestamps crash comparison
Keywords: timezone, naive, aware, utc, datetime, delivery window, compare, TypeError, crash
Paths: shop/shipping/windows.py, shop/platform/clock/instants.py, shop/promotions/coupons.py
Same root cause as the old coupon window fix: naive and aware datetimes compared directly.
Rule: normalize both sides with `canonical_instant` from shop/platform/clock/instants.py (naive means UTC), keep start inclusive and end exclusive.

### B8 Tracking event shape
Keywords: tracking, event, code, description, shipment
Paths: shop/shipping/tracking.py
TrackingEvent is a frozen record with a code and a description.
Rule: build a new event instead of editing one.
