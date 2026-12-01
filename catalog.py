"""Fasada katalogu: składa serwisy obszarów w jeden punkt wejścia dla serwera, skryptów i testów."""
from services.availability import AvailabilityService
from services.cart import CartService
from services.records import RecordService
from services.relations import RelationService


class Catalog:
    def __init__(self, store):
        self.store = store
        self.records = RecordService(store, RelationService())
        self.save, self.list, self.get = self.records.save, self.records.list, self.records.get
        self.history, self.archive = self.records.history, self.records.archive
        self.availability = AvailabilityService(store).check
        self.create_from_cart = CartService(store, self.records).create
