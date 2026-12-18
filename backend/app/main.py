from fastapi import FastAPI

from app.routes import api_router, health

app = FastAPI(
    title="Gestão de Oficina",
    description="API para gestão de orçamentos e negociações.",
    version="0.0.1",
)

app.include_router(health.router)
app.include_router(api_router)
