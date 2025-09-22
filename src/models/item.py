from src.db import Base
from sqlalchemy import Column, Integer, String, ForeignKey

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String, index=True)
    nombre = Column(String)
    cantidad = Column(Integer)
    tienda_id = Column(Integer, ForeignKey("stores.id"))
