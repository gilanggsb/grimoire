from shop.inventory import listing
from shop.inventory.stock import available


def audit_page(rows, page, page_size):
    """Rows of one audit page with the available quantity of each item."""
    return [(name, available(on_hand, reserved)) for name, on_hand, reserved in listing.page_items(rows, page, page_size)]
