# Bugs

### B7 Naive and aware timestamps crash comparison
Keywords: timezone, naive, aware, utc, datetime, delivery window, compare, TypeError, crash
Paths: shop/shipping/windows.py, shop/platform/clock/instants.py, shop/promotions/coupons.py
Same root cause as the old coupon window fix: naive and aware datetimes compared directly.
Rule: normalize both sides with `canonical_instant` from shop/platform/clock/instants.py (naive means UTC), keep start inclusive and end exclusive.
