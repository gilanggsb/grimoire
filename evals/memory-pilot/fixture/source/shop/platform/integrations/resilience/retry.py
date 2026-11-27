import time


def retry_call(operation, attempts=3, initial_delay=0.1, sleep=time.sleep):
    """Retry an operation with exponential backoff between failures."""
    if attempts < 1:
        raise ValueError("attempts must be positive")
    delay = initial_delay
    for attempt in range(attempts):
        try:
            return operation()
        except Exception:
            if attempt + 1 == attempts:
                raise
            sleep(delay)
            delay *= 2
