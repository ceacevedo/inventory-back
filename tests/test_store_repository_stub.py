import pytest
from src.repositories.store_repository import StoreRepository
from src.schemas import StoreCreate
from unittest.mock import MagicMock, patch
from sqlalchemy.exc import SQLAlchemyError
from src.core.exception_handler import AppException

class DummyStore:
    def __init__(self, id=1, nombre="TestStore"):
        self.id = id
        self.nombre = nombre

def get_dummy_session(stores=None, raise_integrity=False, raise_sqlalchemy=False):
    session = MagicMock()
    def query(model):
        q = MagicMock()
        if model.__name__ == "Store":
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

@patch("src.repositories.store_repository.SessionLocal")
def test_list_all_stores_stub(session_local):
    session_local.return_value = get_dummy_session(stores=[DummyStore()])
    repo = StoreRepository()
    result = repo.list_all_stores()
    assert isinstance(result, list)
    assert result[0]["nombre"] == "TestStore"

@patch("src.repositories.store_repository.SessionLocal")
def test_create_store_integrity_error(session_local):
    session_local.return_value = get_dummy_session(raise_integrity=True)
    repo = StoreRepository()
    with pytest.raises(Exception):
        repo.create_store(StoreCreate(nombre="TestStore"))

@patch("src.repositories.store_repository.SessionLocal")
def test_create_store_sqlalchemy_error(session_local):
    from src.core.exception_handler import AppException
    session = MagicMock()
    def query(model):
        q = MagicMock()
        if model.__name__ == "Store":
            q.filter.return_value.first.return_value = None
        return q
    session.query.side_effect = query
    session.add = MagicMock()
    session.commit.side_effect = SQLAlchemyError("SQLAlchemyError")
    session.refresh = MagicMock()
    session.rollback = MagicMock()
    session.close = MagicMock()
    session_local.return_value = session
    repo = StoreRepository()
    with pytest.raises(AppException):
        repo.create_store(StoreCreate(nombre="TestStore"))

@patch("src.repositories.store_repository.SessionLocal")
def test_get_store_by_name_found(session_local):
    store = DummyStore()
    session_local.return_value = get_dummy_session(stores=[store])
    repo = StoreRepository()
    result = repo.get_store_by_name("TestStore")
    assert result["nombre"] == "TestStore"

@patch("src.repositories.store_repository.SessionLocal")
def test_get_store_by_name_not_found(session_local):
    session_local.return_value = get_dummy_session(stores=[])
    repo = StoreRepository()
    result = repo.get_store_by_name("NoStore")
    assert result is None
