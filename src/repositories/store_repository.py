from typing import List
from src.schemas import StoreCreate

from src.models.store import Store
from src.db import SessionLocal
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from src.core.exception_handler import AppException

ERROR_DB = "Error de base de datos"

class StoreRepository:
    def get_store_by_name(self, nombre: str) -> dict | None:
        try:
            db = SessionLocal()
            store = db.query(Store).filter(Store.nombre == nombre).first()
            db.close()
            if store:
                return {"id": store.id, "nombre": store.nombre}
            return None
        except SQLAlchemyError:
            raise AppException(ERROR_DB, status_code=500)
    def list_all_stores(self) -> List[dict]:
        try:
            db = SessionLocal()
            stores = db.query(Store).all()
            db.close()
            return [ {"id": s.id, "nombre": s.nombre} for s in stores ]
        except SQLAlchemyError:
            raise AppException("Error de base de datos", status_code=500)

    def create_store(self, store: StoreCreate) -> dict:
        db = SessionLocal()
        db_store = Store(nombre=store.nombre)
        try:
            db.add(db_store)
            db.commit()
            db.refresh(db_store)
            return {"id": db_store.id, "nombre": db_store.nombre}
        except IntegrityError:
            db.rollback()
            raise AppException("El nombre de la tienda ya existe", status_code=400)
        except SQLAlchemyError:
            db.rollback()
            raise AppException(ERROR_DB, status_code=500)
        finally:
            db.close()
