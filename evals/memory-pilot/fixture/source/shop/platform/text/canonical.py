import unicodedata


def canonical_key(value):
    """Canonical form for user-entered identifiers.

    Width and compatibility variants fold to one form, outer whitespace is
    dropped, and case is folded.
    """
    return unicodedata.normalize("NFKC", value).strip().casefold()
