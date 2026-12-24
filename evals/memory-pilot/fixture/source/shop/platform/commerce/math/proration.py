def prorate_minor(amount_minor, ratios):
    """Share a whole-number amount across ratios, keeping the sum exact.

    Leftover units go to the largest fractional parts first, and earlier
    positions win ties. Negative, empty, or all-zero ratios raise ValueError.
    """
    parts = list(ratios)
    if amount_minor < 0 or not parts or any(part < 0 for part in parts):
        raise ValueError("amount and ratios must be non-negative")
    scale = sum(parts)
    if scale <= 0:
        raise ValueError("ratios must have a positive sum")
    scaled = [amount_minor * part for part in parts]
    shares = [value // scale for value in scaled]
    leftover = amount_minor - sum(shares)
    ranking = sorted(range(len(parts)), key=lambda index: (-(scaled[index] % scale), index))
    for index in ranking[:leftover]:
        shares[index] += 1
    return shares
