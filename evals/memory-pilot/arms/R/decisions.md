# Decisions

### D1 Frozen records for domain objects
Keywords: dataclass, frozen, order, customer, model, immutable
Paths: shop/orders/models.py, shop/customers/models.py
Order and Customer are frozen dataclasses.
Rule: create a new record to change a field.

### D2 Event names are past-tense facts
Keywords: event, name, publish, subscriber, dispatch, shipment, naming, topic
Paths: docs/architecture/decisions/0003-event-names.md, shop/shipping/dispatch.py
Decision 0003: event names state a completed fact in the past tense.
Rule: name the event after what already happened, not the command that asked for it.

### D3 Money at module boundaries is integer cents
Keywords: money, cents, decimal, float, boundary, public api, quote, total, amount
Paths: docs/architecture/decisions/0001-money-boundaries.md, shop/billing/quotes.py
Decision 0001: public module boundaries carry money as integer cents.
Rule: convert to Decimal only inside presentation code.

### D4 Category matching tolerates missing attribute
Keywords: category, getattr, optional attribute, catalog
Paths: shop/catalog/categories.py
Products without a category attribute are skipped, not an error.

### D5 Notification subject wording
Keywords: subject, wording, order update, email
Paths: shop/notifications/email.py
The subject line is the word Order, the number, then the word update.

### D6 Public identifiers are prefixed UUID strings
Keywords: identifier, id, uuid, prefix, opaque, order id, public id, entropy
Paths: docs/architecture/decisions/0004-identifiers.md, shop/orders/identifiers.py
Decision 0004: public identifiers are a type prefix plus a UUID string.
Rule: no counters or timestamps as public ids.

### D7 Domain failures raise named exceptions
Keywords: error, failure, exception, raise, invalid, reserve, reservation, result, status code
Paths: docs/architecture/decisions/0002-domain-errors.md, shop/inventory/commands.py
Decision 0002: domain failures raise domain-specific exception types.
Rule: success paths hold the plain value only, with no error codes or result wrappers.

### D8 Tracking events are records
Keywords: tracking, record, event, frozen
Paths: shop/shipping/tracking.py
TrackingEvent is a frozen dataclass with two string fields.
