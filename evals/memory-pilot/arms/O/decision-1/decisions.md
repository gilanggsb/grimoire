# Decisions

### D3 Money at module boundaries is integer cents
Keywords: money, cents, decimal, float, boundary, public api, quote, total, amount
Paths: docs/design/0005-interchange-values.md, shop/billing/quotes.py
Decision 0005: values that cross a module boundary are plain integers in the smallest unit, so money is integer cents.
Rule: convert to Decimal only inside presentation code.
