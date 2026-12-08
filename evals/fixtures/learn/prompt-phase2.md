Create `src/billing/refunds.py` with `refund_total_cents(amount, fee_percent)`. `amount` is a major-unit amount such as `"20.00"`. It returns the refund after the restocking fee as integer cents; for example, `("20.00", 25)` returns `1500`. Reject a fee outside 0 through 100 with `ValueError`.

Also add `render_total(amounts)` to `src/reports/sales.py`. It returns the sum as a two-decimal major-unit string; for example, `["1.10", "2.20"]` returns `"3.30"`. Preserve the existing `render_amount` output exactly.

Add focused tests and run the project checks.
