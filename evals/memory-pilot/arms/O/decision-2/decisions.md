# Decisions

### D7 Domain failures raise named exceptions
Keywords: error, failure, exception, raise, invalid, reserve, reservation, result, status code
Paths: docs/architecture/decisions/0002-domain-errors.md, shop/inventory/commands.py
Decision 0002: domain failures raise domain-specific exception types.
Rule: success paths hold the plain value only, with no error codes or result wrappers.
