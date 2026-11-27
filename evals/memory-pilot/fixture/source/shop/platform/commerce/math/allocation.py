def allocate_cents(total, percentages):
    """Allocate integer cents by largest remainder, preserving the total."""
    weights = list(percentages)
    if total < 0 or not weights or any(weight < 0 for weight in weights):
        raise ValueError("total and percentages must be non-negative")
    weight_total = sum(weights)
    if weight_total <= 0:
        raise ValueError("percentages must have a positive sum")
    numerators = [total * weight for weight in weights]
    shares = [value // weight_total for value in numerators]
    remainder_count = total - sum(shares)
    order = sorted(range(len(weights)), key=lambda index: (-(numerators[index] % weight_total), index))
    for index in order[:remainder_count]:
        shares[index] += 1
    return shares
