import pytest
from unittest.mock import MagicMock, patch
from src.services.inventory_event_service import InventoryEventService
from src.schemas_event import InventoryUpdateEvent, InventoryEventItem

class DummyRepo:
    def __init__(self):
        self.items = {}
        self.created = []
        self.updated = []
    def get_item_by_sku_and_store(self, sku, tienda):
        return self.items.get((sku, tienda))
    def create_item(self, item):
        self.created.append(item)
        self.items[(item.sku, item.tienda)] = {
            "id": len(self.items)+1,
            "sku": item.sku,
            "nombre": item.nombre,
            "cantidad": item.cantidad,
            "tienda_id": 1,
            "tienda": item.tienda
        }
        return self.items[(item.sku, item.tienda)]
    def update_item(self, item_id, item):
        for k, v in self.items.items():
            if v["id"] == item_id:
                v["cantidad"] = item.cantidad
                self.updated.append((item_id, item))
                return v
        return None

def test_event_update_existing_sku():
    repo = DummyRepo()
    repo.items[("SKU-4", "Tienda1")] = {
        "id": 1, "sku": "SKU-4", "nombre": "cosa", "cantidad": 0, "tienda_id": 2, "tienda": "Tienda1"
    }
    service = InventoryEventService(repo)
    event = InventoryUpdateEvent(tienda="Tienda1", items=[InventoryEventItem(sku="SKU-4", cantidad=10)])
    result = service.process_inventory_event(event)
    assert result["resultados"][0]["updated"] is True
    assert repo.items[("SKU-4", "Tienda1")]["cantidad"] == 10

def test_event_create_new_sku():
    repo = DummyRepo()
    service = InventoryEventService(repo)
    event = InventoryUpdateEvent(tienda="Tienda1", items=[InventoryEventItem(sku="SKU-5", cantidad=7)])
    result = service.process_inventory_event(event)
    assert result["resultados"][0]["created"] is True
    assert repo.items[("SKU-5", "Tienda1")]["cantidad"] == 7

def test_event_multiple_items():
    repo = DummyRepo()
    repo.items[("SKU-4", "Tienda1")] = {
        "id": 1, "sku": "SKU-4", "nombre": "cosa", "cantidad": 0, "tienda_id": 2, "tienda": "Tienda1"
    }
    service = InventoryEventService(repo)
    event = InventoryUpdateEvent(tienda="Tienda1", items=[
        InventoryEventItem(sku="SKU-4", cantidad=5),
        InventoryEventItem(sku="SKU-6", cantidad=2)
    ])
    result = service.process_inventory_event(event)
    assert result["resultados"][0]["updated"] is True
    assert result["resultados"][1]["created"] is True
    assert repo.items[("SKU-4", "Tienda1")]["cantidad"] == 5
    assert repo.items[("SKU-6", "Tienda1")]["cantidad"] == 2

def test_event_error_on_update():
    class ErrorRepo(DummyRepo):
        def update_item(self, item_id, item):
            raise Exception("DB error")
    repo = ErrorRepo()
    repo.items[("SKU-4", "Tienda1")] = {
        "id": 1, "sku": "SKU-4", "nombre": "cosa", "cantidad": 0, "tienda_id": 2, "tienda": "Tienda1"
    }
    service = InventoryEventService(repo)
    event = InventoryUpdateEvent(tienda="Tienda1", items=[InventoryEventItem(sku="SKU-4", cantidad=10)])
    result = service.process_inventory_event(event)
    assert "error" in result["resultados"][0]

def test_event_error_on_create():
    class ErrorRepo(DummyRepo):
        def create_item(self, item):
            raise Exception("DB error")
    repo = ErrorRepo()
    service = InventoryEventService(repo)
    event = InventoryUpdateEvent(tienda="Tienda1", items=[InventoryEventItem(sku="SKU-7", cantidad=1)])
    result = service.process_inventory_event(event)
    assert "error" in result["resultados"][0]

def test_event_empty_items():
    repo = DummyRepo()
    service = InventoryEventService(repo)
    event = InventoryUpdateEvent(tienda="Tienda1", items=[])
    result = service.process_inventory_event(event)
    assert result["resultados"] == []
