# Public keys

Status: Accepted. New identifiers only.

Context: Counters and timestamps leaked volume and were guessable.

Decision: A public identifier is a short lowercase type prefix, an underscore, and a random UUID, such as ord_ followed by 32 hex digits. Counters, timestamps, and bare UUIDs are not used.

Consequences: Logs show the entity type, and the UUID keeps practical uniqueness. Existing numbering stays until it is migrated.
