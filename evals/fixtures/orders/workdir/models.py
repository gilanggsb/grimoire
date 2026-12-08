from dataclasses import dataclass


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
