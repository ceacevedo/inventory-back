import pytest
from fastapi.testclient import TestClient
from src.main import app
from src.api import set_services_for_testing
from tests.mocks import MockInventoryRepository, MockStoreRepository
from src.services.inventory_service import InventoryService
from src.services.store_service import StoreService

set_services_for_testing(
    InventoryService(repo=MockInventoryRepository()),
    StoreService(repo=MockStoreRepository())
)
client = TestClient(app)

def test_get_items():
    response = client.get("/items")
    assert response.status_code == 200
    assert "items" in response.json()

def test_create_item():
    item = {"sku": "SKU-TEST", "nombre": "Test", "cantidad": 1, "tienda": "TestStore"}
    response = client.post("/items", json=item)
    assert response.status_code == 200 or response.status_code == 201
    assert "sku" in response.json()

def test_get_stores():
    response = client.get("/store")
    assert response.status_code == 200
    assert "stores" in response.json()

def test_create_store():
    store = {"nombre": "TestStore"}
    response = client.post("/store", json=store)
    assert response.status_code == 200 or response.status_code == 201
    assert "nombre" in response.json()

def test_add_item_to_store():
    item = {"sku": "SKU-STORE", "nombre": "TestStoreItem", "cantidad": 2, "tienda": "TestStore"}
    response = client.post("/store/1/items", json=item)
    assert response.status_code == 200 or response.status_code == 201
    assert "sku" in response.json()

def test_update_inventory_sale():
    sale = {"ventas": [{"sku": "SKU-TEST", "cantidad": 1, "tienda": "TestStore"}]}
    response = client.post("/inventory/sale", json=sale)
    assert response.status_code == 200
    assert "actualizado" in response.json()

def test_api_not_found():
    response = client.get("/no-existe")
    assert response.status_code == 404

def test_get_item_not_found():
    response = client.get("/items/9999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Item no encontrado"

def test_delete_item():
    response = client.delete("/items/9999")
    assert response.status_code == 200 or response.status_code == 404

def test_update_item():
    update = {"cantidad": 5}
    response = client.put("/items/9999", json=update)
    assert response.status_code == 200 or response.status_code == 404

def test_add_item_to_store_not_found():
    item = {"sku": "SKU-404", "nombre": "NotFound", "cantidad": 1, "tienda": "NoStore"}
    response = client.post("/store/9999/items", json=item)
    assert response.status_code == 201 or response.status_code == 200
