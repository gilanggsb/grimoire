# Bugs

### B7 Naive and aware timestamps crash comparison
Keywords: timezone, naive, aware, utc, datetime, delivery window, compare, TypeError, crash
Paths: shop/shipping/windows.py, shop/core/time.py, shop/promotions/coupons.py
Same root cause as the old coupon window fix: naive and aware datetimes compared directly.
Rule: normalize both sides with `as_utc` from shop/core/time.py (naive means UTC), keep start inclusive and end exclusive.
