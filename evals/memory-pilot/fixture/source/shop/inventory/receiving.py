from shop.core import outcome


def receive(on_hand, delivered):
    """Add a supplier delivery to the shelf count."""
    if delivered <= 0:
        return outcome.Outcome(False, error="delivery must be positive")
    return outcome.Outcome(True, value=on_hand + delivered)
