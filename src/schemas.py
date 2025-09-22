from pydantic import BaseModel
from typing import List, Optional

class ItemCreate(BaseModel):
    sku: str
    nombre: str
    cantidad: int
    tienda: str

class ItemUpdate(BaseModel):
    nombre: Optional[str] = None
    cantidad: Optional[int] = None
    tienda: Optional[str] = None

class StoreCreate(BaseModel):
    nombre: str

class SaleItem(BaseModel):
    sku: str
    cantidad: int
    tienda: str

class SaleUpdate(BaseModel):
    ventas: List[SaleItem]
