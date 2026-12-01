"""Zapis, wersjonowanie, odczyt i archiwizacja rekordów każdej kolekcji."""
from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from uuid import uuid4

from models import MODELS, DomainError, check, parse_model


def get_record(data, collection, identity):
    check(collection in MODELS, "Nieznana kolekcja")
    if identity not in data[collection]:
        raise DomainError("Nie znaleziono obiektu: " + identity, 404)
    return data[collection][identity]


def active(data, collection, identity):
    item = get_record(data, collection, identity)
    check(not item["archived"], "Obiekt jest zarchiwizowany: " + identity)
    return item["versions"][-1]


class RecordService:
    def __init__(self, store, relations):
        self.store = store
        self.relations = relations

    def save(self, collection, payload, identity=None):
        return self.store.transaction(lambda data: self.save_in(data, collection, payload, identity))

    def save_in(self, data, collection, payload, identity=None):
        """Zapisz obiekt w ramach transakcji wywołującego."""
        check(collection in MODELS, "Nieznana kolekcja")
        check(isinstance(payload, dict), "Wymagany obiekt JSON")
        object_id = identity or str(uuid4())
        if identity is None:
            item = {"archived": False, "versions": []}
            body = deepcopy(payload)
        else:
            item = get_record(data, collection, identity)
            previous = active(data, collection, identity)
            expected = payload.get("expected_version")
            if type(expected) is not int or expected != previous["version"]:
                raise DomainError("Konflikt wersji. Podaj aktualne expected_version.", 409)
            body = {key: deepcopy(value) for key, value in previous.items()
                    if key not in {"id", "version", "saved_at", "snapshot"}}
            body.update({key: deepcopy(value) for key, value in payload.items() if key != "expected_version"})
        model = parse_model(collection, body)
        self.relations.validate(data, collection, object_id, model)
        result = asdict(model)
        result.update(id=object_id, version=len(item["versions"]) + 1,
                      saved_at=datetime.now(timezone.utc).isoformat())
        if collection == "packages":
            result["snapshot"] = self.relations.snapshot(data, model.target)
        item["versions"].append(result)
        data[collection][object_id] = item
        return result

    def list(self, collection):
        check(collection in MODELS, "Nieznana kolekcja")
        return [dict(item["versions"][-1], archived=item["archived"])
                for item in self.store.read()[collection].values()]

    def get(self, collection, identity, version=None):
        item = get_record(self.store.read(), collection, identity)
        if version is None:
            return dict(item["versions"][-1], archived=item["archived"])
        for body in item["versions"]:
            if body["version"] == version:
                return body
        raise DomainError("Nie znaleziono wersji", 404)

    def history(self, collection, identity):
        return get_record(self.store.read(), collection, identity)["versions"]

    def archive(self, collection, identity, expected_version):
        def operation(data):
            item = get_record(data, collection, identity)
            if type(expected_version) is not int or item["versions"][-1]["version"] != expected_version:
                raise DomainError("Konflikt wersji", 409)
            check(not item["archived"], "Obiekt jest już zarchiwizowany")
            item["archived"] = True
            item["archived_at"] = datetime.now(timezone.utc).isoformat()
            return {"id": identity, "archived": True}
        return self.store.transaction(operation)
