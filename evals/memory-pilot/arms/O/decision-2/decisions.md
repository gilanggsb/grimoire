# Decisions

### D7 Domain failures raise named exceptions
Keywords: error, failure, exception, raise, invalid, reserve, reservation, result, status code
Paths: docs/design/0007-failure-types.md, shop/inventory/commands.py, shop/platform/errors/domain.py
Decision 0007: domain failures raise a named exception type that derives from `DomainError` in shop/platform/errors/domain.py.
Rule: success paths hold the plain value only, with no error codes or result wrappers.
