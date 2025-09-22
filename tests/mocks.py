from src.schemas import ItemCreate, ItemUpdate, SaleUpdate, StoreCreate

class MockInventoryRepository:
    def __init__(self):
        self.items = []
        self.next_id = 1
    def list_all_items(self):
        return self.items
    def create_item(self, item: ItemCreate):
        new_item = {
            "id": self.next_id,
            "sku": item.sku,
            "nombre": item.nombre,
            "cantidad": item.cantidad,
            "tienda_id": 1,
            "tienda": item.tienda
        }
        self.items.append(new_item)
        self.next_id += 1
        return new_item
    def get_item(self, item_id):
        for i in self.items:
            if i["id"] == item_id:
                return i
        return None
    def update_item(self, item_id, update: ItemUpdate):
        for i in self.items:
            if i["id"] == item_id:
                i["cantidad"] = update.cantidad
                return i
        return None
    def delete_item(self, item_id):
        self.items = [i for i in self.items if i["id"] != item_id]
        return None
    def list_items_by_store(self, store_id):
        return [i for i in self.items if i["tienda_id"] == store_id]
    def add_item_to_store(self, _, item: ItemCreate):
        return self.create_item(item)
    def update_inventory_by_sale(self, _):
        # Simula respuesta con las claves esperadas por el endpoint
        return {
            "actualizado": True,
            "errores": [],
            "procesados": [
                {"sku": "SKU-TEST", "cantidad": 1, "tienda": "TestStore"}
            ]
        }

class MockStoreRepository:
    def __init__(self):
        self.stores = [{"id": 1, "nombre": "TestStore"}]
        self.next_id = 2
    def get_store_by_name(self, nombre):
        for s in self.stores:
            if s["nombre"] == nombre:
                return s
        return None
    def list_all_stores(self):
        return self.stores
    def create_store(self, store: StoreCreate):
        new_store = {"id": self.next_id, "nombre": store.nombre}
        self.stores.append(new_store)
        self.next_id += 1
        return new_store
