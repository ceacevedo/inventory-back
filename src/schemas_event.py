from pydantic import BaseModel
from typing import List

class InventoryEventItem(BaseModel):
    sku: str
    cantidad: int

class InventoryUpdateEvent(BaseModel):
    tienda: str
    items: List[InventoryEventItem]
