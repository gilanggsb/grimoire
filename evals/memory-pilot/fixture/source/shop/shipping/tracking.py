from dataclasses import dataclass


@dataclass(frozen=True)
class TrackingEvent:
    code: str
    description: str
