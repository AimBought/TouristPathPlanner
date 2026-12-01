"""Zamiana koszyka klienta na ofertę i pakiet w jednej transakcji."""
from copy import deepcopy

from models import check


class CartService:
    def __init__(self, store, records):
        self.store = store
        self.records = records

    def create(self, payload):
        """Utwórz ofertę ze składu koszyka i powiązany pakiet w jednym zapisie."""
        check(isinstance(payload, dict), "Wymagany obiekt JSON")
        allowed = {"name", "description", "items", "audience", "min_participants",
                   "max_participants", "valid_from", "valid_to"}
        check(not set(payload) - allowed, "Nieznane pola koszyka")

        def operation(data):
            offer = self.records.save_in(data, "offers", {
                key: deepcopy(payload[key]) for key in ("name", "description", "items") if key in payload})
            package = self.records.save_in(data, "packages", {
                **{key: deepcopy(value) for key, value in payload.items() if key != "items"},
                "target": {"kind": "offer", "id": offer["id"]}})
            return {"offer": offer, "package": package}

        return self.store.transaction(operation)
