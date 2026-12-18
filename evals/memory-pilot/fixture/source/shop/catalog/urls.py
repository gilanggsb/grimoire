def slugify(name):
    """Link slug used by the old storefront."""
    return name.strip().lower().replace(" ", "-")
