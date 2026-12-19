"""Customer receipts. Support answers "did I get my money?" from `outbox`.

A customer gets a receipt for every payment and every payback, written in the same step as the
ledger entry: `receipt(db, booking_id, what, cents)`, where `cents` is the money that changed hands.
"""


def receipt(db, booking_id, what, cents):
    db["outbox"].append({"ref": booking_id, "what": what, "amount": cents})


def messages(db):
    return list(db["outbox"])
