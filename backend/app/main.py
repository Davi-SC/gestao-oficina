from fastapi import FastAPI

from app.exceptions import register_exception_handlers
from app.routes import api_router, health

app = FastAPI(
    title="Gestão de Oficina",
    description="API para gestão de orçamentos e negociações.",
    version="0.0.1",
)

register_exception_handlers(app)
app.include_router(health.router)
app.include_router(api_router)
