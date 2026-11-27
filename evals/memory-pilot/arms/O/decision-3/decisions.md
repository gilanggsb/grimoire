# Decisions

### D2 Event names are past-tense facts
Keywords: event, name, publish, subscriber, dispatch, shipment, naming, topic
Paths: docs/architecture/decisions/0003-event-names.md, shop/shipping/dispatch.py
Decision 0003: event names state a completed fact in the past tense.
Rule: name the event after what already happened, not the command that asked for it.
