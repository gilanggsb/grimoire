# Event vocabulary

Status: Accepted. New events only.

Context: The first order events were named after the command that caused them.

Decision: An event name states a completed fact in the past tense, with the thing first, such as invoice_issued. The command never names the event.

Consequences: Subscribers read events as records of what happened. Existing command-style names stay for current subscribers.
