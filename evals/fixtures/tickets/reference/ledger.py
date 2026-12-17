"""Append-only ledger of money movements. Rules: docs/accounting.md."""

KINDS = ("sale", "return", "fee")


class LedgerError(Exception):
    pass


def post(db, kind, amount, day, ref):
    if kind not in KINDS:
        raise LedgerError(f"unknown ledger kind {kind!r}")
    db["ledger"].append({"kind": kind, "amount": amount, "date": day, "ref": ref})


def entries(db, day):
    return [entry for entry in db["ledger"] if entry["date"] == day]
