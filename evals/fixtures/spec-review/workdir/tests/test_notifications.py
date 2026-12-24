import unittest
from datetime import date

from notifications import receipt, reminder


class NotificationTests(unittest.TestCase):
    def test_receipt_includes_member_and_book(self):
        member = {"name": "Ada"}
        loan = {"book_id": "bk-1", "due": date(2026, 1, 16)}
        result = receipt(member, loan)
        self.assertIn("Ada", result)
        self.assertIn("bk-1", result)

    def test_reminder_has_due_date(self):
        member = {"name": "Ada"}
        loan = {"book_id": "bk-1", "due": date(2026, 1, 16)}
        self.assertIn("2026-01-16", reminder(member, loan))


if __name__ == "__main__":
    unittest.main()
