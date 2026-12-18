# Decisions

### D2 Event names are past-tense facts
Keywords: event, name, publish, subscriber, dispatch, shipment, naming, topic
Paths: docs/design/0009-event-vocabulary.md, shop/shipping/dispatch.py
Decision 0009: event names state a completed fact in the past tense, with the thing first.
Rule: name the event after what already happened, not the command that asked for it.
