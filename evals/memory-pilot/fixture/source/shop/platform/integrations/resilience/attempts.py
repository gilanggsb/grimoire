import time


def run_with_attempts(operation, attempts=3, base_delay=0.1, sleep=time.sleep, max_delay=2.0):
    """Run an operation, retrying failures with doubling pauses.

    The first pause is base_delay and no pause exceeds max_delay. The last
    failure is re-raised.
    """
    if attempts < 1:
        raise ValueError("attempts must be positive")
    pause = base_delay
    for attempt in range(attempts):
        try:
            return operation()
        except Exception as failure:
            if attempt + 1 == attempts:
                raise failure
            sleep(pause)
            pause = min(pause * 2, max_delay)
