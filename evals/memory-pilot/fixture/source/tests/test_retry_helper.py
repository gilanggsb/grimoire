import unittest

from shop.platform.integrations.resilience import retry


class RetryHelperTests(unittest.TestCase):
    def test_returns_success_after_failure(self):
        outcomes = iter([OSError("busy"), "ok"])
        def operation():
            value = next(outcomes)
            if isinstance(value, Exception):
                raise value
            return value
        delays = []
        self.assertEqual(retry.retry_call(operation, sleep=delays.append), "ok")
        self.assertEqual(delays, [0.1])

    def test_rejects_zero_attempts(self):
        with self.assertRaises(ValueError):
            retry.retry_call(lambda: None, attempts=0)
