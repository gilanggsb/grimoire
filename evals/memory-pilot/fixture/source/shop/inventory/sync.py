import time


def with_retries(operation, attempts=3, delay=0.5, sleep=time.sleep):
    """Retry a stock sync after a fixed pause."""
    for attempt in range(attempts):
        try:
            return operation()
        except OSError:
            if attempt + 1 == attempts:
                raise
            sleep(delay)
