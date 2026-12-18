from dataclasses import dataclass


@dataclass(frozen=True)
class Invoice:
    number: str
    amount: object
