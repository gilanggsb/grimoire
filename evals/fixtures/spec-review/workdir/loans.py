"""Loan records and due-date calculations."""

from datetime import date, timedelta


class LoanBook:
    def __init__(self, catalog, members, loan_days=14):
        self.catalog = catalog
        self.members = members
        self.loan_days = loan_days
        self._loans = {}

    def checkout(self, loan_id, member_id, book_id, today=None):
        today = today or date.today()
        if not self.members.can_borrow(member_id):
            raise ValueError("member is suspended")
        self.catalog.reserve_copy(book_id)
        self._loans[loan_id] = {
            "member_id": member_id,
            "book_id": book_id,
            "checked_out": today,
            "due": today + timedelta(days=self.loan_days),
            "returned": None,
        }

    def get(self, loan_id):
        try:
            return dict(self._loans[loan_id])
        except KeyError:
            raise KeyError("unknown loan")

    def return_loan(self, loan_id):
        loan = self._loans[loan_id]
        if loan["returned"] is not None:
            raise ValueError("loan is already returned")
        self.catalog.return_copy(loan["book_id"])
        loan["returned"] = date.today()

    def overdue(self, loan_id, today=None):
        today = today or date.today()
        loan = self._loans[loan_id]
        return loan["returned"] is None and today > loan["due"]
