import unittest
from datetime import date, timedelta

from catalog import Catalog
from loans import LoanBook
from members import MemberRegistry


class LoanTests(unittest.TestCase):
    def setUp(self):
        catalog = Catalog()
        catalog.add("bk-1", "The Long Way")
        members = MemberRegistry()
        members.add("m-1", "Ada", "ada@example.test")
        self.loans = LoanBook(catalog, members)

    def test_checkout_sets_due_date(self):
        start = date(2026, 1, 2)
        self.loans.checkout("loan-1", "m-1", "bk-1", today=start)
        self.assertEqual(self.loans.get("loan-1")["due"], start + timedelta(days=14))

    def test_suspended_member_cannot_checkout(self):
        self.loans.members.suspend("m-1")
        with self.assertRaises(ValueError):
            self.loans.checkout("loan-1", "m-1", "bk-1", today=date(2026, 1, 2))

    def test_overdue_loan(self):
        start = date(2026, 1, 2)
        self.loans.checkout("loan-1", "m-1", "bk-1", today=start)
        self.assertTrue(self.loans.overdue("loan-1", today=start + timedelta(days=15)))

    def test_returned_loan_is_not_overdue(self):
        start = date(2026, 1, 2)
        self.loans.checkout("loan-1", "m-1", "bk-1", today=start)
        self.loans.return_loan("loan-1")
        self.assertFalse(self.loans.overdue("loan-1", today=start + timedelta(days=30)))


if __name__ == "__main__":
    unittest.main()
