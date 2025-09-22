from src.repositories.store_repository import StoreRepository
from src.schemas import StoreCreate

class StoreService:
    def __init__(self, repo=None):
        from src.repositories.store_repository import StoreRepository
        self.repo = repo if repo is not None else StoreRepository()

    def list_all_stores(self):
        return self.repo.list_all_stores()

    def create_store(self, store: StoreCreate):
        return self.repo.create_store(store)
