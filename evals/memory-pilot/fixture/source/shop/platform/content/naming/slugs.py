import re


def normalize_slug(value):
    """Create a lowercase ASCII-style slug from display text."""
    words = re.sub(r"[^a-z0-9]+", "-", value.strip().lower())
    return words.strip("-")
