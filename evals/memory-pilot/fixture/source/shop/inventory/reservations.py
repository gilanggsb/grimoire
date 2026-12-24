def reserve(current, requested):
    if requested < 0 or requested > current:
        raise ValueError("invalid reservation quantity")
    return current - requested
