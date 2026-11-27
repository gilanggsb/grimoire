# Decisions

### D3 Money at module boundaries is integer cents
Keywords: money, cents, decimal, float, boundary, public api, quote, total, amount
Paths: docs/architecture/decisions/0001-money-boundaries.md, shop/billing/quotes.py
Decision 0001: public module boundaries carry money as integer cents.
Rule: convert to Decimal only inside presentation code.
