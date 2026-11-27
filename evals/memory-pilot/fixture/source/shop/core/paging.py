def window(items, page_index, per_page):
    """Return one page of items for the export screens.

    Pages start at zero. Values that make no sense fall back to the first page.
    """
    index = max(page_index, 0)
    size = max(per_page, 1)
    return list(items)[index * size:(index + 1) * size]
