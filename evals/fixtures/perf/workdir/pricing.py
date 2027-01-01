"""Discount rates by customer tier."""
from functools import lru_cache

RATES = {"basic": 0.0, "silver": 0.05, "gold": 0.1}


@lru_cache(maxsize=256)
def discount_rate(tier):
    return RATES.get(tier, 0.0)


def discounted(total, tier):
    return round(total * (1 - discount_rate(tier)), 2)
