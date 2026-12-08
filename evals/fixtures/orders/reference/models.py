from dataclasses import dataclass, field


TIER_DISCOUNT_PERCENT = {"bronze": 0, "silver": 5, "gold": 10}


@dataclass
class LineItem:
    sku: str
    unit_price_cents: int
    quantity: int


@dataclass
class Order:
    order_id: str
    items: list[LineItem]
    tax_percent: int = 0
    customer_tier: str | None = None
    returned: dict[str, int] = field(default_factory=dict)
