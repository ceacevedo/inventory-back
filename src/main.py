
from fastapi import FastAPI
from src.api import router
from src.core.exception_handler import add_exception_handlers
from src.db import Base, engine

app = FastAPI(title="API Central de Inventario")
app.include_router(router)
add_exception_handlers(app)

@app.on_event("startup")
def create_tables():
	Base.metadata.create_all(bind=engine)
