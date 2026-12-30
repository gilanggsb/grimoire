"""Tiny stock ledger: a quantity and a reserved count per SKU.

An entry is a dict: {"quantity": int, "reserved": int}.
"""


def new_ledger():
    """Return an empty ledger."""
    return {}


def quantity(ledger, sku):
    """Units held for sku, 0 when the sku is unknown."""
    entry = ledger.get(sku)
    return entry["quantity"] if entry else 0


def reserved(ledger, sku):
    """Units reserved for sku, 0 when the sku is unknown."""
    entry = ledger.get(sku)
    return entry["reserved"] if entry else 0


def available(ledger, sku):
    """Units that may still be reserved."""
    return quantity(ledger, sku) - reserved(ledger, sku)
