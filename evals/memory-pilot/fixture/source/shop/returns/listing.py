from shop.platform.sequences.slicing import slice_for_page


def page_returns(returns, page, page_size):
    start, end = slice_for_page(page, page_size)
    return list(returns)[start:end]
