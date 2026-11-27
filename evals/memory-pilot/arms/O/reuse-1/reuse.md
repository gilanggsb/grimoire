# Reuse

### R4 Exact cent allocation exists
Keywords: split, allocate, tender, payment, percentage, weights, cents, remainder, largest remainder, proportional
Paths: shop/platform/commerce/math/allocation.py
A helper `allocate_cents` already splits integer cents by weights, keeps the total exact, and breaks ties by input order.
Rule: do not write a second remainder-distribution routine.
