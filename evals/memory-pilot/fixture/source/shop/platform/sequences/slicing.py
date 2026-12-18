def slice_for_page(page, page_size):
    """Return the (start, end) offsets of a 1-based page.

    Page and page size must both be positive, otherwise ValueError is raised.
    """
    if page < 1 or page_size < 1:
        raise ValueError("page and page_size must be positive")
    start = (page - 1) * page_size
    return start, start + page_size
