# Reuse

### R1 Order total calculation
Keywords: order total, lines, price, quantity, sum
Paths: shop/orders/totals.py
order_total already sums line price times quantity into one Decimal.
Rule: reuse it for order-level totals.

### R2 Working-day date arithmetic exists
Keywords: working days, business days, weekend, holiday, closed dates, due date, deadline, calendar
Paths: shop/platform/calendar/scheduling/cadence.py
A helper `roll_forward` already skips Saturdays, Sundays, and a set of blocked dates, keeps the time of day of a datetime, and rejects negative day counts.
Rule: do not write a second weekday loop.

### R3 Products by category
Keywords: catalog, category, products, filter
Paths: shop/catalog/categories.py
products_in_category filters on an optional category attribute and ignores products without one.

### R4 Exact cent allocation exists
Keywords: split, allocate, tender, payment, percentage, weights, cents, remainder, largest remainder, proportional
Paths: shop/platform/commerce/math/proration.py
A helper `prorate_minor` already splits integer cents by weights, keeps the total exact, breaks ties by input order, and rejects unusable weights.
Rule: do not write a second remainder-distribution routine.

### R5 Retry with backoff exists
Keywords: retry, backoff, exponential, attempts, delay, supplier, flaky, sleep, resilience
Paths: shop/platform/integrations/resilience/attempts.py
A helper `run_with_attempts` already retries an operation with doubling delays up to a cap, accepts a sleep callable, and re-raises the last failure.
Rule: do not write a second retry loop.

### R6 Order notification subject
Keywords: email, subject, notification, order update
Paths: shop/notifications/email.py
subject_for_order builds the customer-facing subject line from an order number.

### R7 Slug helper exists
Keywords: slug, url, segment, lowercase, hyphen, punctuation, display name, normalize
Paths: shop/platform/content/naming/handles.py
A helper `make_handle` already lowercases, folds accents to base letters, collapses punctuation and whitespace runs to one hyphen, and trims edge hyphens.
Rule: do not write a second slug regex.

### R8 Available stock helper
Keywords: stock, available, on hand, reserved
Paths: shop/inventory/stock.py
available subtracts reserved quantity from on-hand quantity and clamps at zero.
