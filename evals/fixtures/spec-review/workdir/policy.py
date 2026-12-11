"""Small policy helpers shared by the service."""


def loan_window(member_type):
    windows = {"adult": 14, "student": 21, "staff": 28}
    try:
        return windows[member_type]
    except KeyError:
        raise ValueError("unknown member type")


def can_renew(loan, renewals):
    return loan["returned"] is None and renewals < 2
