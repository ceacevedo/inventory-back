# ...existing code...

from fastapi import APIRouter, Depends, HTTPException
from src.services.inventory_service import InventoryService
from src.services.store_service import StoreService
from src.schemas import ItemCreate, ItemUpdate, StoreCreate, SaleUpdate

router = APIRouter()

inventory_service = InventoryService()
store_service = StoreService()

def set_services_for_testing(inv_service, st_service):
    global inventory_service, store_service
    inventory_service = inv_service
    store_service = st_service

@router.get("/items")
def get_items():
    return {"items": inventory_service.list_all_items()}

@router.post("/items")
def create_item(item: ItemCreate):
    return inventory_service.create_item(item)

@router.get("/items/{item_id}")
def get_item(item_id: int):
    item = inventory_service.get_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return item

@router.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate):
    return inventory_service.update_item(item_id, item)

@router.delete("/items/{item_id}")
def delete_item(item_id: int):
    inventory_service.delete_item(item_id)
    return {"deleted": True}

@router.get("/store")
def get_stores():
    return {"stores": store_service.list_all_stores()}

@router.post("/store")
def create_store(store: StoreCreate):
    return store_service.create_store(store)

@router.get("/store/{store_id}/items")
def get_store_items(store_id: int):
    return {"items": inventory_service.list_items_by_store(store_id)}

@router.post("/store/{store_id}/items")
def add_item_to_store(store_id: int, item: ItemCreate):
    return inventory_service.add_item_to_store(store_id, item)

from fastapi.responses import JSONResponse

@router.post("/inventory/sale")
def update_inventory_sale(sale: SaleUpdate):
    result = inventory_service.update_inventory_by_sale(sale)
    if result["errores"] and result["procesados"]:
        return JSONResponse(content=result, status_code=207)
    elif result["errores"] and not result["procesados"]:
        return JSONResponse(content=result, status_code=400)
    else:
        return result
