from dataclasses import dataclass


@dataclass(frozen=True)
class Outcome:
    ok: bool
    value: object = None
    error: object = None
