"""Member records and borrowing eligibility."""


class MemberRegistry:
    def __init__(self):
        self._members = {}

    def add(self, member_id, name, email):
        self._members[member_id] = {
            "name": name,
            "email": email,
            "active": True,
        }

    def get(self, member_id):
        try:
            return dict(self._members[member_id])
        except KeyError:
            raise KeyError("unknown member")

    def suspend(self, member_id):
        self._members[member_id]["active"] = False

    def can_borrow(self, member_id):
        return self._members[member_id]["active"]
