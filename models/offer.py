from dataclasses import dataclass

from .common import Reference
from .validation import check, string


@dataclass(frozen=True)
class OfferItem(Reference):
    quantity: int = 1

    def __post_init__(self):
        super().__post_init__()
        check(type(self.quantity) is int and self.quantity > 0, "quantity musi być dodatnią liczbą całkowitą")


@dataclass(frozen=True)
class Offer:
    """Zestaw produktów i usług; oferta może być składnikiem pakietu."""
    name: str
    description: str
    items: list[OfferItem]

    def __post_init__(self):
        string(self.name, "name"); string(self.description, "description")
        check(bool(self.items), "Oferta wymaga co najmniej jednego składnika")
        refs = [(x.kind, x.id) for x in self.items]
        check(len(refs) == len(set(refs)), "Powtórzony składnik; użyj quantity")
