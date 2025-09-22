from src.repositories.inventory_repository import InventoryRepository
from src.schemas_event import InventoryUpdateEvent
from src.schemas import ItemCreate

class InventoryEventService:
    def __init__(self, repo=None):
        self.repo = repo if repo is not None else InventoryRepository()

    def process_inventory_event(self, event: InventoryUpdateEvent):
        results = []
        for item in event.items:
            item_data = ItemCreate(
                sku=item.sku,
                nombre="",
                cantidad=item.cantidad,
                tienda=event.tienda
            )
            try:
                # Si el SKU existe, actualiza cantidad; si no, crea el item
                existing = self.repo.get_item_by_sku_and_store(item.sku, event.tienda)
                if existing:
                    update = self.repo.update_item(existing["id"], ItemCreate(
                        sku=item.sku,
                        nombre=existing["nombre"],
                        cantidad=item.cantidad,
                        tienda=event.tienda
                    ))
                    results.append({"sku": item.sku, "updated": True})
                else:
                    self.repo.create_item(item_data)
                    results.append({"sku": item.sku, "created": True})
            except Exception as e:
                results.append({"sku": item.sku, "error": str(e)})
        return {"resultados": results}
