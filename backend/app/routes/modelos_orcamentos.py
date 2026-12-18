from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from app.enums import CategoriaModelo
from app.schemas import ModeloOrcamentoCreate, ModeloOrcamentoRead, ModeloOrcamentoUpdate

router = APIRouter(prefix="/modelos-orcamento", tags=["Modelos de Orçamento"])


@router.post("", response_model=ModeloOrcamentoRead, status_code=status.HTTP_201_CREATED)
def create_modelo_orcamento(dados: ModeloOrcamentoCreate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.get("", response_model=list[ModeloOrcamentoRead])
def list_modelos_orcamento(
    categoria: CategoriaModelo | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.get("/{modelo_id}", response_model=ModeloOrcamentoRead)
def read_modelo_orcamento(modelo_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.patch("/{modelo_id}", response_model=ModeloOrcamentoRead)
def update_modelo_orcamento(modelo_id: UUID, dados: ModeloOrcamentoUpdate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.delete("/{modelo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_modelo_orcamento(modelo_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")
