# Orders

This small project calculates order totals.
It also provides a thin request-handler layer for order operations.
The service works with in-memory `Order` objects.

Product has not decided whether a loyalty discount is applied before or after tax.
Record an assumption rather than deciding this silently when implementing tiers.

Run all checks with:

    scripts/check.sh
