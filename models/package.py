from dataclasses import dataclass

from .common import Reference
from .validation import check, period, string


@dataclass(frozen=True)
class Package:
    """Pakiet wskazuje ofertę lub pojedynczy produkt i określa warunki udziału."""
    name: str
    description: str
    target: Reference
    audience: str = "individual"
    min_participants: int = 1
    max_participants: int = 1
    valid_from: str | None = None
    valid_to: str | None = None

    def __post_init__(self):
        string(self.name, "name"); string(self.description, "description")
        check(self.audience in {"individual", "group"}, "audience: individual albo group")
        check(type(self.min_participants) is int and type(self.max_participants) is int
              and 0 < self.min_participants <= self.max_participants, "Nieprawidłowy zakres liczby uczestników")
        period(self.valid_from, self.valid_to)
