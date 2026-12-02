"""Text helpers."""


def truncate(text, width=80):
    """Shorten text to width, adding an ellipsis when needed."""
    if len(text) <= width:
        return text
    return text[:width - 3] + "..."
