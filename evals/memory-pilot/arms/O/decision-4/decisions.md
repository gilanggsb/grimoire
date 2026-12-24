# Decisions

### D6 Public identifiers are prefixed UUID strings
Keywords: identifier, id, uuid, prefix, opaque, order id, public id, entropy
Paths: docs/design/0010-public-keys.md, shop/orders/identifiers.py
Decision 0010: public identifiers are a type prefix, an underscore, and a UUID.
Rule: no counters, timestamps, or bare UUIDs as public ids.
