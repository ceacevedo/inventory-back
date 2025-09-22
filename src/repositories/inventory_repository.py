
from typing import List, Optional
from src.schemas import ItemCreate, ItemUpdate, SaleUpdate
from src.models.item import Item
from src.models.store import Store
from src.db import SessionLocal
from src.repositories.store_repository import StoreRepository
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from src.core.exception_handler import AppException

ERROR_DB = "Error de base de datos"

class InventoryRepository:
    def __init__(self, store_repo=None):
        if store_repo is None:
            from src.repositories.store_repository import StoreRepository
            self.store_repo = StoreRepository()
        else:
            self.store_repo = store_repo
    def get_item_by_sku_and_store(self, sku: str, tienda: str) -> Optional[dict]:
        try:
            db = SessionLocal()
            store_repo = StoreRepository()
            store = store_repo.get_store_by_name(tienda)
            if not store:
                db.close()
                return None
            item = db.query(Item).filter(Item.sku == sku, Item.tienda_id == store["id"]).first()
            if item:
                result = {
                    "id": item.id,
                    "sku": item.sku,
                    "nombre": item.nombre,
                    "cantidad": item.cantidad,
                    "tienda_id": item.tienda_id,
                    "tienda": tienda
                }
                db.close()
                return result
            db.close()
            return None
        except SQLAlchemyError:
            raise AppException(ERROR_DB, status_code=500)
    def list_all_items(self) -> List[dict]:
        try:
            db = SessionLocal()
            items = db.query(Item).all()
            result = []
            for i in items:
                store = db.query(Store).filter(Store.id == i.tienda_id).first()
                tienda_nombre = store.nombre if store else None
                result.append({
                    "id": i.id,
                    "sku": i.sku,
                    "nombre": i.nombre,
                    "cantidad": i.cantidad,
                    "tienda_id": i.tienda_id,
                    "tienda": tienda_nombre
                })
            db.close()
            return result
        except SQLAlchemyError:
            raise AppException(ERROR_DB, status_code=500)

    def create_item(self, item: ItemCreate) -> dict:
        store_repo = StoreRepository()
        store = store_repo.get_store_by_name(item.tienda)
        if not store:
            raise AppException(f"La tienda '{item.tienda}' no existe", status_code=404)
        db = SessionLocal()
        # Validar si ya existe el SKU en la tienda
        existing = db.query(Item).filter(Item.sku == item.sku, Item.tienda_id == store["id"]).first()
        if existing:
            db.close()
            raise AppException("El SKU ya existe en la tienda. Usa PUT para actualizar la cantidad.", status_code=400)
        db_item = Item(sku=item.sku, nombre=item.nombre, cantidad=item.cantidad, tienda_id=store["id"])
        try:
            db.add(db_item)
            db.commit()
            db.refresh(db_item)
            return {"id": db_item.id, "sku": db_item.sku, "nombre": db_item.nombre, "cantidad": db_item.cantidad, "tienda_id": db_item.tienda_id}
        except IntegrityError:
            db.rollback()
            raise AppException("Error de integridad al crear el item", status_code=400)
        except SQLAlchemyError:
            db.rollback()
            raise AppException(ERROR_DB, status_code=500)
        finally:
            db.close()

    def get_item(self, item_id: int) -> Optional[dict]:
        try:
            db = SessionLocal()
            item = db.query(Item).filter(Item.id == item_id).first()
            if item:
                store = db.query(Store).filter(Store.id == item.tienda_id).first()
                tienda_nombre = store.nombre if store else None
                result = {
                    "id": item.id,
                    "sku": item.sku,
                    "nombre": item.nombre,
                    "cantidad": item.cantidad,
                    "tienda_id": item.tienda_id,
                    "tienda": tienda_nombre
                }
                db.close()
                return result
            db.close()
            return None
        except SQLAlchemyError:
            raise AppException(ERROR_DB, status_code=500)

    def update_item(self, item_id: int, item: ItemUpdate) -> dict:
        db = SessionLocal()
        try:
            db_item = db.query(Item).filter(Item.id == item_id).first()
            if db_item:
                for field, value in item.model_dump().items():
                    if value is not None:
                        setattr(db_item, field, value)
                db.commit()
                db.refresh(db_item)
                result = {"id": db_item.id, "sku": db_item.sku, "nombre": db_item.nombre, "cantidad": db_item.cantidad, "tienda_id": db_item.tienda_id}
            else:
                result = None
            return result
        except SQLAlchemyError:
            db.rollback()
            raise AppException(ERROR_DB, status_code=500)
        finally:
            db.close()

    def delete_item(self, item_id: int) -> None:
        db = SessionLocal()
        try:
            db_item = db.query(Item).filter(Item.id == item_id).first()
            if db_item:
                db.delete(db_item)
                db.commit()
        except SQLAlchemyError:
            db.rollback()
            raise AppException(ERROR_DB, status_code=500)
        finally:
            db.close()

    def list_items_by_store(self, store_id: int) -> List[dict]:
        try:
            db = SessionLocal()
            items = db.query(Item).filter(Item.tienda_id == store_id).all()
            store = db.query(Store).filter(Store.id == store_id).first()
            tienda_nombre = store.nombre if store else None
            result = []
            for i in items:
                result.append({
                    "id": i.id,
                    "sku": i.sku,
                    "nombre": i.nombre,
                    "cantidad": i.cantidad,
                    "tienda_id": i.tienda_id,
                    "tienda": tienda_nombre
                })
            db.close()
            return result
        except SQLAlchemyError:
            raise AppException("Error de base de datos", status_code=500)

    def add_item_to_store(self, store_id: int, item: ItemCreate) -> dict:
        db = SessionLocal()
        db_item = Item(sku=item.sku, nombre=item.nombre, cantidad=item.cantidad, tienda_id=store_id)
        try:
            db.add(db_item)
            db.commit()
            db.refresh(db_item)
            return {"id": db_item.id, "sku": db_item.sku, "nombre": db_item.nombre, "cantidad": db_item.cantidad, "tienda_id": db_item.tienda_id}
        except IntegrityError:
            db.rollback()
            raise AppException("El SKU del item ya existe en la tienda", status_code=400)
        except SQLAlchemyError:
            db.rollback()
            raise AppException(ERROR_DB, status_code=500)
        finally:
            db.close()

    def update_inventory_by_sale(self, sale: SaleUpdate) -> dict:
        db = SessionLocal()
        errores = []
        procesados = []
        try:
            for venta in sale.ventas:
                store = self.store_repo.get_store_by_name(venta.tienda)
                if not store:
                    errores.append({
                        "sku": venta.sku,
                        "tienda": venta.tienda,
                        "error": f"La tienda '{venta.tienda}' no existe"
                    })
                    continue
                db_item = db.query(Item).filter(Item.sku == venta.sku, Item.tienda_id == store["id"]).first()
                if not db_item:
                    errores.append({
                        "sku": venta.sku,
                        "tienda": venta.tienda,
                        "error": f"El SKU '{venta.sku}' no existe en la tienda '{venta.tienda}'"
                    })
                    continue
                if db_item.cantidad < venta.cantidad:
                    errores.append({
                        "sku": venta.sku,
                        "tienda": venta.tienda,
                        "error": f"No hay suficiente existencia para vender {venta.cantidad} unidades. Stock actual: {db_item.cantidad}"
                    })
                    continue
                db_item.cantidad -= venta.cantidad
                procesados.append({
                    "sku": venta.sku,
                    "tienda": venta.tienda,
                    "vendido": venta.cantidad
                })
            db.commit()
            return {
                "procesados": procesados,
                "errores": errores
            }
        except SQLAlchemyError:
            db.rollback()
            raise AppException(ERROR_DB, status_code=500)
        finally:
            db.close()
