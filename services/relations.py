"""Relacje między rekordami: referencje, skład ofert, reguły wykluczeń i kopie celu pakietu."""
from copy import deepcopy

from models import REF_COLLECTION, Reference, check
from services.records import active


class RelationService:
    def validate(self, data, collection, identity, model):
        if collection == "visits":
            active(data, "attractions", model.attraction_id)
        if collection == "exclusions":
            for ref in model.items:
                active(data, REF_COLLECTION[ref.kind], ref.id)
        if collection == "offers":
            found = set()
            # Graf zawierania: różne produkty mogą wskazywać tę samą atrakcję.
            def walk(ref, path):
                check((ref.kind, ref.id) not in path, "Cykl w składzie ofert")
                found.add((ref.kind, ref.id))
                target_collection = REF_COLLECTION[ref.kind]
                if target_collection == "offers" and ref.id == identity:
                    children = model.items
                else:
                    target = active(data, target_collection, ref.id)
                    children = target["items"] if ref.kind == "offer" else []
                    children = [Reference(x["kind"], x["id"]) for x in children]
                for child in children:
                    walk(child, path | {(ref.kind, ref.id)})
            walk(Reference("offer", identity), set())
            for item in data["exclusions"].values():
                rule = item["versions"][-1]
                clash = sum((x["kind"], x["id"]) in found for x in rule["items"])
                check(item["archived"] or clash < 2, "Składniki wykluczają się: " + rule["name"])

    def snapshot(self, data, ref):
        """Zamroź cel pakietu razem z atomami i składem podofert."""
        result = deepcopy(active(data, REF_COLLECTION[ref.kind], ref.id))
        result["kind"] = ref.kind
        if ref.kind == "visit":
            result["attraction_snapshot"] = deepcopy(active(data, "attractions", result["attraction_id"]))
        if ref.kind == "offer":
            result["item_snapshots"] = [
                {"quantity": item["quantity"], "snapshot": self.snapshot(data, Reference(item["kind"], item["id"]))}
                for item in result["items"]]
        return result
