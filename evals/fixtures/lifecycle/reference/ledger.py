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


def _check_sku(sku):
    if not isinstance(sku, str) or not sku.strip():
        raise ValueError("sku must be a non-empty string")


def _check_qty(qty):
    if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
        raise ValueError("qty must be a whole number above zero")


def add_stock(ledger, sku, qty):
    """Add qty units of sku. Returns the new quantity."""
    _check_sku(sku)
    _check_qty(qty)
    entry = ledger.setdefault(sku, {"quantity": 0, "reserved": 0})
    entry["quantity"] += qty
    return entry["quantity"]


def reserve(ledger, sku, qty):
    """Reserve qty units of sku. Returns the units still available."""
    _check_qty(qty)
    if sku not in ledger:
        raise KeyError(sku)
    if qty > available(ledger, sku):
        raise ValueError("not enough available stock")
    ledger[sku]["reserved"] += qty
    return available(ledger, sku)


def release(ledger, sku, qty):
    """Release qty reserved units of sku. Returns the units still reserved."""
    _check_qty(qty)
    if sku not in ledger:
        raise KeyError(sku)
    if qty > reserved(ledger, sku):
        raise ValueError("not that many units are reserved")
    ledger[sku]["reserved"] -= qty
    return ledger[sku]["reserved"]
