from dataclasses import dataclass

from .common import Reference
from .validation import check, string


@dataclass(frozen=True)
class Exclusion:
    """Jawna reguła: wskazane składniki nie mogą wystąpić razem w jednej ofercie, także w podofertach."""
    name: str
    description: str
    items: list[Reference]

    def __post_init__(self):
        string(self.name, "name"); string(self.description, "description")
        check(len({(x.kind, x.id) for x in self.items}) == len(self.items) >= 2,
              "Wykluczenie wymaga co najmniej dwóch różnych składników")
