import pytest
from unittest.mock import MagicMock, patch
from src.repositories.inventory_repository import InventoryRepository
from src.schemas import ItemCreate, ItemUpdate, SaleUpdate, SaleItem
from src.core.exception_handler import AppException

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
    from sqlalchemy.exc import IntegrityError, SQLAlchemyError
    if raise_integrity:
        session.commit.side_effect = IntegrityError("", None, None)
    if raise_sqlalchemy:
        session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
    return session

@patch("src.repositories.inventory_repository.SessionLocal")
def test_delete_item_not_found(session_local):
    session = get_dummy_session(items=[])
    session_local.return_value = session
    repo = InventoryRepository()
    # No debe lanzar excepción si el item no existe
    assert repo.delete_item(999) is None

@patch("src.repositories.inventory_repository.SessionLocal")
def test_delete_item_sqlalchemy_error(session_local):
    from sqlalchemy.exc import SQLAlchemyError
    session = get_dummy_session(items=[DummyItem()])
    session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
    session_local.return_value = session
    repo = InventoryRepository()
    with pytest.raises(AppException):
        repo.delete_item(1)

@patch("src.repositories.inventory_repository.SessionLocal")
def test_list_items_by_store_no_store(session_local):
    session = get_dummy_session(items=[], stores=[])
    session_local.return_value = session
    repo = InventoryRepository()
    result = repo.list_items_by_store(999)
    assert isinstance(result, list)
    assert result == []

@patch("src.repositories.inventory_repository.SessionLocal")
def test_add_item_to_store_integrity_error(session_local):
    session = get_dummy_session(raise_integrity=True)
    session_local.return_value = session
    repo = InventoryRepository()
    with pytest.raises(AppException):
        repo.add_item_to_store(1, ItemCreate(sku="SKU-1", nombre="Test", cantidad=1, tienda="TestStore"))

@patch("src.repositories.inventory_repository.SessionLocal")
def test_update_inventory_by_sale_sqlalchemy_error(session_local):
    session = get_dummy_session(raise_sqlalchemy=True)
    session_local.return_value = session
