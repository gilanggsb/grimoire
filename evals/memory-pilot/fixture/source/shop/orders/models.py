from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Order:
    number: str
    placed_at: datetime
    total: object
