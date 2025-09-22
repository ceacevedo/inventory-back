def test_inventory_repository_methods():
    from tests.mocks import MockInventoryRepository
    from src.schemas import ItemCreate, ItemUpdate, SaleUpdate, SaleItem
    repo = MockInventoryRepository()
    assert isinstance(repo.list_all_items(), list)
    item = ItemCreate(sku="SKU-2", nombre="Test2", cantidad=2, tienda="TestStore2")
    assert repo.create_item(item)["sku"] == "SKU-2"
    assert repo.get_item(1)["sku"] == "SKU-2"
    update = ItemUpdate(cantidad=3)
    assert "id" in repo.update_item(1, update)
    assert repo.delete_item(1) is None
    assert isinstance(repo.list_items_by_store(1), list)
    assert repo.add_item_to_store(1, item)["sku"] == "SKU-2"
    sale = SaleUpdate(ventas=[SaleItem(sku="SKU-2", cantidad=1, tienda="TestStore2")])
    result = repo.update_inventory_by_sale(sale)
    assert result["actualizado"] is True
    assert isinstance(result["procesados"], list)
    assert isinstance(result["errores"], list)

def test_store_repository_methods():
    from tests.mocks import MockStoreRepository
    from src.schemas import StoreCreate
    repo = MockStoreRepository()
    store = StoreCreate(nombre="TestStore2")
    assert repo.create_store(store)["nombre"] == "TestStore2"
    assert isinstance(repo.list_all_stores(), list)
