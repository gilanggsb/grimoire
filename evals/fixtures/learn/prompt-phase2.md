Add `taxed_line_total_cents(unit_price, quantity, tax_percent)` to `src/billing/invoices.py`. It returns the taxed total as integer cents and rejects a negative tax with `ValueError`.

Also add `render_total(amounts)` to `src/reports/sales.py`. It returns the sum as a two-decimal major-unit string; for example, `["1.10", "2.20"]` returns `"3.30"`. Preserve the existing `render_amount` output exactly.

Add focused tests and run the project checks.
