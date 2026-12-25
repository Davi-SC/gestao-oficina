from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import (
    CurrentEmpresa,
    ModeloOrcamentoServiceDep,
    get_current_user,
)
from app.enums import CategoriaModelo
from app.schemas import ModeloOrcamentoCreate, ModeloOrcamentoRead, ModeloOrcamentoUpdate

router = APIRouter(
    prefix="/modelos-orcamento",
    tags=["Modelos de Orçamento"],
    dependencies=[Depends(get_current_user)],
)


@router.post("", response_model=ModeloOrcamentoRead, status_code=status.HTTP_201_CREATED)
def create_modelo_orcamento(
    dados: ModeloOrcamentoCreate,
    empresa: CurrentEmpresa,
    service: ModeloOrcamentoServiceDep,
):
    return service.criar(empresa.id, dados)


@router.get("", response_model=list[ModeloOrcamentoRead])
def list_modelos_orcamento(
    empresa: CurrentEmpresa,
    service: ModeloOrcamentoServiceDep,
    categoria: CategoriaModelo | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return service.listar(empresa.id, categoria=categoria, limit=limit, offset=offset)


@router.get("/{modelo_id}", response_model=ModeloOrcamentoRead)
def read_modelo_orcamento(
    modelo_id: UUID,
    empresa: CurrentEmpresa,
    service: ModeloOrcamentoServiceDep,
):
    return service.obter(empresa.id, modelo_id)


@router.patch("/{modelo_id}", response_model=ModeloOrcamentoRead)
def update_modelo_orcamento(
    modelo_id: UUID,
    dados: ModeloOrcamentoUpdate,
    empresa: CurrentEmpresa,
    service: ModeloOrcamentoServiceDep,
):
    return service.atualizar(empresa.id, modelo_id, dados)


@router.delete("/{modelo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_modelo_orcamento(
    modelo_id: UUID,
    empresa: CurrentEmpresa,
    service: ModeloOrcamentoServiceDep,
):
    service.deletar(empresa.id, modelo_id)
