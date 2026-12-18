from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    email: str
    name: str
