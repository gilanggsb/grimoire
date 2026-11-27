from shop.core.paging import window


def export_page(customers, page_index, per_page):
    """One page of customer emails for the nightly export."""
    return [customer.email for customer in window(customers, page_index, per_page)]
