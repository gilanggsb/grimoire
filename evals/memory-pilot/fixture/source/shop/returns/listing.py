from shop.core.paging import page_bounds


def page_returns(returns, page, page_size):
    start, end = page_bounds(page, page_size)
    return list(returns)[start:end]
