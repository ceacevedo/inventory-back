import pytest
from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError

@patch("src.repositories.inventory_repository.SessionLocal")
def test_get_item_found(session_local):
    item = DummyItem()
    store = DummyStore()
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.filter.return_value.first.return_value = item
        elif model.__name__ == "Store":
            q.filter.return_value.first.return_value = store
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    result = repo.get_item(1)
    assert result["sku"] == "SKU-1"

@patch("src.repositories.inventory_repository.SessionLocal")
def test_get_item_not_found(session_local):
    def query(model):
        q = MagicMock()
        q.filter.return_value.first.return_value = None
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    result = repo.get_item(1)
    assert result is None

@patch("src.repositories.inventory_repository.StoreRepository.get_store_by_name")
@patch("src.repositories.inventory_repository.SessionLocal")
def test_create_item_store_not_found(session_local, mock_get_store):
    mock_get_store.return_value = None
    session_local.return_value = get_dummy_session()
    repo = InventoryRepository()
    from src.core.exception_handler import AppException
    with pytest.raises(AppException):
        repo.create_item(ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="NoExiste"))

@patch("src.repositories.inventory_repository.StoreRepository.get_store_by_name")
@patch("src.repositories.inventory_repository.SessionLocal")
def test_create_item_sku_exists(session_local, mock_get_store):
    store = {"id": 1, "nombre": "TestStore"}
    mock_get_store.return_value = store
    item = DummyItem()
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.filter.return_value.first.return_value = item
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    from src.core.exception_handler import AppException
    with pytest.raises(AppException):
        repo.create_item(ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore"))

@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_item_sqlalchemy_error(session_local):
    item = DummyItem()
    session = get_dummy_session(items=[item])
    session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
    session_local.return_value = session
    repo = InventoryRepository()
    update = ItemUpdate(cantidad=5)
    from src.core.exception_handler import AppException
    with pytest.raises(AppException):
        repo.update_item(1, update)

@patch("src.repositories.inventory_repository.SessionLocal")
def test_delete_item_sqlalchemy_error(session_local):
    item = DummyItem()
    session = get_dummy_session(items=[item])
    session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
    session_local.return_value = session
    repo = InventoryRepository()
    from src.core.exception_handler import AppException
    with pytest.raises(AppException):
        repo.delete_item(1)

@patch("src.repositories.inventory_repository.SessionLocal")
def test_add_item_to_store_sqlalchemy_error(session_local):
    session = get_dummy_session()
    session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
    session_local.return_value = session
    repo = InventoryRepository()
    from src.core.exception_handler import AppException
    with pytest.raises(AppException):
        repo.add_item_to_store(1, ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore"))

@patch("src.repositories.inventory_repository.StoreRepository.get_store_by_name")
@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_inventory_by_sale_store_not_found(session_local, mock_get_store):
    mock_get_store.return_value = None
    session_local.return_value = get_dummy_session()
    repo = InventoryRepository()
    sale = SaleUpdate(ventas=[SaleItem(sku="SKU-1", cantidad=1, tienda="NoExiste")])
    result = repo.update_inventory_by_sale(sale)
    assert len(result["errores"]) == 1

@patch("src.repositories.inventory_repository.StoreRepository.get_store_by_name")
@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_inventory_by_sale_sku_not_found(session_local, mock_get_store):
    store = {"id": 1, "nombre": "TestStore"}
    mock_get_store.return_value = store
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.filter.return_value.first.return_value = None
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.commit = MagicMock()
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    sale = SaleUpdate(ventas=[SaleItem(sku="SKU-1", cantidad=1, tienda="TestStore")])
    result = repo.update_inventory_by_sale(sale)
    assert len(result["errores"]) == 1

@patch("src.repositories.inventory_repository.StoreRepository.get_store_by_name")
@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_inventory_by_sale_stock_insuficiente(session_local, mock_get_store):
    store = {"id": 1, "nombre": "TestStore"}
    mock_get_store.return_value = store
    item = DummyItem(cantidad=1)
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.filter.return_value.first.return_value = item
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.commit = MagicMock()
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    sale = SaleUpdate(ventas=[SaleItem(sku="SKU-1", cantidad=5, tienda="TestStore")])
    result = repo.update_inventory_by_sale(sale)
    assert len(result["errores"]) == 1

@patch("src.repositories.inventory_repository.SessionLocal")
def test_list_all_items_sqlalchemy_error(session_local):
    session = get_dummy_session()
    session.query.side_effect = SQLAlchemyError("SQLAlchemyError")
    session_local.return_value = session
    repo = InventoryRepository()
    from src.core.exception_handler import AppException
    with pytest.raises(AppException):
        repo.list_all_items()
import pytest
from src.repositories.inventory_repository import InventoryRepository
from src.schemas import ItemCreate, ItemUpdate, SaleUpdate, SaleItem
from unittest.mock import MagicMock, patch

class DummyItem:
    def __init__(self, id=1, sku="SKU-1", nombre="Test", cantidad=10, tienda_id=1):
        self.id = id
        self.sku = sku
        self.nombre = nombre
        self.cantidad = cantidad
        self.tienda_id = tienda_id

class DummyStore:
    def __init__(self, id=1, nombre="TestStore"):
        self.id = id
        self.nombre = nombre

def get_dummy_session(items=None, stores=None, raise_integrity=False, raise_sqlalchemy=False):
    session = MagicMock()
    # Query for Item
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.all.return_value = items or []
            q.filter.return_value.first.side_effect = lambda: (items or [None])[0]
        elif model.__name__ == "Store":
            q.all.return_value = stores or []
            q.filter.return_value.first.side_effect = lambda: (stores or [None])[0]
        return q
    session.query.side_effect = query
    session.add = MagicMock()
    session.commit = MagicMock()
    session.refresh = MagicMock()
    session.rollback = MagicMock()
    session.close = MagicMock()
    if raise_integrity:
        session.commit.side_effect = Exception("IntegrityError")
    if raise_sqlalchemy:
        session.query.side_effect = Exception("SQLAlchemyError")
    return session

@patch("src.repositories.inventory_repository.SessionLocal")
def test_list_all_items_stub(session_local):
    session_local.return_value = get_dummy_session(items=[DummyItem()])
    repo = InventoryRepository()
    result = repo.list_all_items()
    assert isinstance(result, list)
    assert result[0]["sku"] == "SKU-1"

@patch("src.repositories.inventory_repository.SessionLocal")
def test_create_item_integrity_error(session_local):
    session_local.return_value = get_dummy_session(raise_integrity=True)
    repo = InventoryRepository()
    with pytest.raises(Exception):
        repo.create_item(ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore"))

@patch("src.repositories.inventory_repository.SessionLocal")
def test_create_item_sqlalchemy_error(session_local):
    session_local.return_value = get_dummy_session(raise_sqlalchemy=True)
    repo = InventoryRepository()
    with pytest.raises(Exception):
        repo.create_item(ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore"))

@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_item_found(session_local):
    item = DummyItem()
    session_local.return_value = get_dummy_session(items=[item])
    repo = InventoryRepository()
    update = ItemUpdate(cantidad=5)
    result = repo.update_item(1, update)
    assert result["cantidad"] == 5

@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_item_not_found(session_local):
    session_local.return_value = get_dummy_session(items=[])
    repo = InventoryRepository()
    update = ItemUpdate(cantidad=5)
    result = repo.update_item(1, update)
    assert result is None

@patch("src.repositories.inventory_repository.SessionLocal")
def test_delete_item_found(session_local):
    item = DummyItem()
    session_local.return_value = get_dummy_session(items=[item])
    repo = InventoryRepository()
    assert repo.delete_item(1) is None

@patch("src.repositories.inventory_repository.SessionLocal")
def test_list_items_by_store_stub(session_local):
    item = DummyItem()
    store = DummyStore()
    # El stub debe retornar el item en la consulta por tienda
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.filter.return_value.all.return_value = [item]
        elif model.__name__ == "Store":
            q.filter.return_value.first.return_value = store
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    result = repo.list_items_by_store(1)
    assert isinstance(result, list)
    assert result[0]["tienda"] == "TestStore"

@patch("src.repositories.inventory_repository.SessionLocal")
def test_add_item_to_store_integrity_error(session_local):
    session_local.return_value = get_dummy_session(raise_integrity=True)
    repo = InventoryRepository()
    with pytest.raises(Exception):
        repo.add_item_to_store(1, ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore"))

@patch("src.repositories.inventory_repository.SessionLocal")
@patch("src.repositories.inventory_repository.StoreRepository.get_store_by_name")
def test_update_inventory_by_sale_stub(mock_get_store, session_local):
    item = DummyItem()
    store = {"id": 1, "nombre": "TestStore"}
    mock_get_store.return_value = store
    def query(model):
        q = MagicMock()
        if model.__name__ == "Item":
            q.filter.return_value.first.return_value = item
        return q
    session = MagicMock()
    session.query.side_effect = query
    session.commit = MagicMock()
    session.close = MagicMock()
    session_local.return_value = session
    repo = InventoryRepository()
    sale = SaleUpdate(ventas=[SaleItem(sku="SKU-1", cantidad=1, tienda="TestStore")])
    result = repo.update_inventory_by_sale(sale)
    assert "procesados" in result
    assert "errores" in result
