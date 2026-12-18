import unittest

from shop.platform.integrations.resilience import attempts


class AttemptsHelperTests(unittest.TestCase):
    def test_returns_success_after_failure(self):
        outcomes = iter([OSError("busy"), "ok"])
        def operation():
            value = next(outcomes)
            if isinstance(value, Exception):
                raise value
            return value
        delays = []
        self.assertEqual(attempts.run_with_attempts(operation, sleep=delays.append), "ok")
        self.assertEqual(delays, [0.1])

    def test_rejects_zero_attempts(self):
        self.assertRaises(ValueError, attempts.run_with_attempts, lambda: None, attempts=0)
