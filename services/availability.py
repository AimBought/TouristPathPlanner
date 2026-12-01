"""Dostępność pakietu w danym dniu: kopia składu i bieżące wyłączenia."""
from models import REF_COLLECTION, iso_date
from services.records import get_record


class AvailabilityService:
    def __init__(self, store):
        self.store = store

    def check(self, identity, at):
        iso_date(at)
        data = self.store.read()
        item = get_record(data, "packages", identity)
        package = item["versions"][-1]
        status = ("archived" if item["archived"] else
                  "planned" if package["valid_from"] and at < package["valid_from"] else
                  "expired" if package["valid_to"] and at > package["valid_to"] else "current")
        reasons = [] if status == "current" else ["Status pakietu: " + status]
        seen = set()
        def inspect(collection, snapshot):
            key = (collection, snapshot["id"])
            if key in seen:
                return
            seen.add(key)
            item = get_record(data, collection, snapshot["id"])
            if item["archived"]:
                reasons.append("Zarchiwizowano: " + snapshot["name"])
            for closure in item["versions"][-1].get("closures", []):
                if closure["start"] <= at <= closure["end"]:
                    reasons.append(snapshot["name"] + ": " + closure["reason"])
        def walk(snapshot):
            inspect(REF_COLLECTION[snapshot["kind"]], snapshot)
            if snapshot["kind"] == "visit":
                inspect("attractions", snapshot["attraction_snapshot"])
            for child in snapshot.get("item_snapshots", []):
                walk(child["snapshot"])
        walk(package["snapshot"])
        return {"package_id": identity, "date": at, "status": status,
                "available": not reasons, "reasons": reasons}
