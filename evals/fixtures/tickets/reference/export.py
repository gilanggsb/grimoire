"""Nightly export for finance: one CSV row per ledger entry of a day."""

import ledger
import money

# ledger kind -> account code in finance's chart of accounts
ACCOUNTS = {"sale": "4000", "return": "4100", "fee": "4200"}


def rows(db, day):
    lines = ["date,account,amount,ref"]
    for entry in ledger.entries(db, day):
        lines.append(f"{day},{ACCOUNTS[entry['kind']]},{money.fmt(entry['amount'])},{entry['ref']}")
    return lines
