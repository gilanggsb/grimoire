import re
import unicodedata


def make_handle(value):
    """Turn display text into a lowercase handle for use in links.

    Accented letters fall back to their base letter. Every run of other
    characters becomes one hyphen, with none left at the edges.
    """
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")
