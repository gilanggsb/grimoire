# Bugs

### B3 Tax rounding off by a cent
Keywords: tax, rounding, half-up, float, cents, currency, 1.27, 1.28
Paths: shop/billing/tax.py, shop/platform/ledger/precision.py, shop/billing/refunds.py
Same root cause as the old refund total fix: binary float rounding on money.
Rule: currency rounding goes through the ledger helper `settle` in shop/platform/ledger/precision.py (half-up), never the builtin round. Convert inputs to Decimal through str before multiplying, because a float product loses the tie.
