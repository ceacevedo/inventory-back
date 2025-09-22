import pytest
from unittest.mock import MagicMock, patch

@pytest.fixture(autouse=True)
def mock_db(monkeypatch):
    from src import db
    monkeypatch.setattr(db, "SessionLocal", MagicMock)
