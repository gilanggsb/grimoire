# Reuse

### R4 Exact cent allocation exists
Keywords: split, allocate, tender, payment, percentage, weights, cents, remainder, largest remainder, proportional
Paths: shop/platform/commerce/math/proration.py
A helper `prorate_minor` already splits integer cents by weights, keeps the total exact, breaks ties by input order, and rejects unusable weights.
Rule: do not write a second remainder-distribution routine.
