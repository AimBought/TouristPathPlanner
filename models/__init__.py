"""Jawne struktury domenowe, każda w osobnym pliku. Dataclass definiuje schemat zapisywany w JSON."""
from .attraction import AtomicAttraction
from .common import Closure, Reference
from .exclusion import Exclusion
from .offer import Offer, OfferItem
from .package import Package
from .service import AdditionalService
from .validation import DomainError, check, iso_date, period, string
from .visit import VisitProduct

MODELS = {"attractions": AtomicAttraction, "visits": VisitProduct,
          "services": AdditionalService, "offers": Offer, "packages": Package,
          "exclusions": Exclusion}
REF_COLLECTION = {"visit": "visits", "service": "services", "offer": "offers"}


def parse_model(collection, body):
    """Zbuduj dataclass, odrzucając nieznane pola i wadliwe struktury zagnieżdżone."""
    check(isinstance(body, dict), "Wymagany obiekt JSON")
    data = dict(body)
    try:
        if "closures" in data:
            check(collection in {"attractions", "services"} and isinstance(data["closures"], list),
                  "closures dozwolone jako lista dla atrakcji i usług")
            data["closures"] = [Closure(**item) for item in data["closures"]]
        if collection in {"offers", "exclusions"}:
            check(isinstance(data.get("items"), list), "items musi być listą")
            item_type = OfferItem if collection == "offers" else Reference
            data["items"] = [item_type(**item) for item in data["items"]]
        if collection == "packages":
            check(isinstance(data.get("target"), dict), "target musi być referencją {kind, id}")
            data["target"] = Reference(**data["target"])
        return MODELS[collection](**data)
    except (TypeError, AttributeError) as exc:
        raise DomainError("Niepoprawna struktura: " + str(exc))
