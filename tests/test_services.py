def test_inventory_service_methods():
    from src.services.inventory_service import InventoryService
    from src.schemas import ItemCreate, ItemUpdate, SaleUpdate, SaleItem
    from tests.mocks import MockInventoryRepository
    service = InventoryService(repo=MockInventoryRepository())
    item = ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore")
    assert service.create_item(item)["sku"] == "SKU-1"
    assert isinstance(service.list_all_items(), list)
    assert service.get_item(1)["sku"] == "SKU-1"
    update = ItemUpdate(cantidad=2)
    assert "id" in service.update_item(1, update)
    assert service.delete_item(1) is None
    assert isinstance(service.list_items_by_store(1), list)
    assert service.add_item_to_store(1, item)["sku"] == "SKU-1"
    sale = SaleUpdate(ventas=[SaleItem(sku="SKU-1", cantidad=1, tienda="TestStore")])
    result = service.update_inventory_by_sale(sale)
    assert result["actualizado"] is True
    assert isinstance(result["procesados"], list)
    assert isinstance(result["errores"], list)

def test_store_service_methods():
    from src.services.store_service import StoreService
    from src.schemas import StoreCreate
    from tests.mocks import MockStoreRepository
    service = StoreService(repo=MockStoreRepository())
    store = StoreCreate(nombre="TestStore")
    assert service.create_store(store)["nombre"] == "TestStore"
    assert isinstance(service.list_all_stores(), list)
