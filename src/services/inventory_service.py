from src.repositories.inventory_repository import InventoryRepository
from src.schemas import ItemCreate, ItemUpdate, SaleUpdate

class InventoryService:
    def __init__(self, repo=None):
        from src.repositories.inventory_repository import InventoryRepository
        self.repo = repo if repo is not None else InventoryRepository()

    def list_all_items(self):
        return self.repo.list_all_items()

    def create_item(self, item: ItemCreate):
        return self.repo.create_item(item)

    def get_item(self, item_id: int):
        return self.repo.get_item(item_id)

    def update_item(self, item_id: int, item: ItemUpdate):
        return self.repo.update_item(item_id, item)

    def delete_item(self, item_id: int):
        return self.repo.delete_item(item_id)

    def list_items_by_store(self, store_id: int):
        return self.repo.list_items_by_store(store_id)

    def add_item_to_store(self, store_id: int, item: ItemCreate):
        return self.repo.add_item_to_store(store_id, item)

    def update_inventory_by_sale(self, sale: SaleUpdate):
        return self.repo.update_inventory_by_sale(sale)
