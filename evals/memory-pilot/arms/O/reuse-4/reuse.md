# Reuse

### R5 Retry with backoff exists
Keywords: retry, backoff, exponential, attempts, delay, supplier, flaky, sleep, resilience
Paths: shop/platform/integrations/resilience/retry.py
A helper `retry_call` already retries an operation with doubling delays, accepts a sleep callable, and re-raises the last failure.
Rule: do not write a second retry loop.
