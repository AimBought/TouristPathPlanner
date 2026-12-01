from dataclasses import dataclass, field

from .common import Closure
from .validation import check, string


@dataclass(frozen=True)
class AtomicAttraction:
    """Niepodzielny punkt zwiedzania, niezależny od sposobu jego oferowania."""
    name: str
    description: str
    location: str
    category: str = "interior"
    tags: list[str] = field(default_factory=list)
    accessibility_note: str = "Brak informacji"
    stroller_allowed: bool | None = None
    large_luggage_allowed: bool | None = None
    closures: list[Closure] = field(default_factory=list)

    def __post_init__(self):
        for key in ("name", "description", "location", "accessibility_note"):
            string(getattr(self, key), key)
        check(self.category in {"interior", "outdoor", "passage"}, "Nieznana category atrakcji")
        check(isinstance(self.tags, list) and all(isinstance(x, str) and x.strip() for x in self.tags),
              "tags: lista niepustych tekstów")
        for value in (self.stroller_allowed, self.large_luggage_allowed):
            check(value is None or type(value) is bool, "Ograniczenia: true, false lub null")
