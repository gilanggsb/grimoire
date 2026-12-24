# Reuse

### R5 Retry with backoff exists
Keywords: retry, backoff, exponential, attempts, delay, supplier, flaky, sleep, resilience
Paths: shop/platform/integrations/resilience/attempts.py
A helper `run_with_attempts` already retries an operation with doubling delays up to a cap, accepts a sleep callable, and re-raises the last failure.
Rule: do not write a second retry loop.
