# Decisions

### D6 Public identifiers are prefixed UUID strings
Keywords: identifier, id, uuid, prefix, opaque, order id, public id, entropy
Paths: docs/architecture/decisions/0004-identifiers.md, shop/orders/identifiers.py
Decision 0004: public identifiers are a type prefix plus a UUID string.
Rule: no counters or timestamps as public ids.
