# Failure types

Status: Accepted. Replaces the Outcome wrapper used by the receiving flow.

Context: Early code returned status wrappers, so callers had to inspect every result.

Decision: A domain failure raises a named exception type that derives from DomainError in the shared errors package. A success returns the plain value, with no status tuples, wrappers, or error codes.

Consequences: Callers handle named failure types. Older flows keep their wrapper until they are rewritten.
