"""Struktury współdzielone przez kilka modeli."""
from dataclasses import dataclass

from .validation import check, iso_date, period, string


@dataclass(frozen=True)
class Closure:
    start: str
    end: str
    reason: str

    def __post_init__(self):
        iso_date(self.start); iso_date(self.end)
        period(self.start, self.end)
        string(self.reason, "reason")


@dataclass(frozen=True)
class Reference:
    kind: str
    id: str

    def __post_init__(self):
        check(self.kind in {"visit", "service", "offer"}, "kind: visit, service albo offer")
        string(self.id, "id")
