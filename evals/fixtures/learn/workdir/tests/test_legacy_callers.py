import unittest

from billing.credits import credit_cents
from billing.statements import statement_total_cents


class LegacyCallerTests(unittest.TestCase):
    def test_credit(self):
        self.assertEqual(credit_cents("10.00", 50), 1500)

    def test_statement_total(self):
        self.assertEqual(statement_total_cents(["1.10", "2.20"]), 330)


if __name__ == "__main__":
    unittest.main()
