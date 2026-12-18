from fastapi import APIRouter

from app.routes import auth, clientes, empresas, health, modelos_orcamentos, orcamentos, public

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(empresas.router)
api_router.include_router(clientes.router)
api_router.include_router(modelos_orcamentos.router)
api_router.include_router(orcamentos.router)
api_router.include_router(public.router)

__all__ = ["api_router", "health"]
