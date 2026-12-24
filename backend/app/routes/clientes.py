from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import (
    ClienteServiceDep,
    CurrentEmpresa,
    get_current_empresa,
)
from app.schemas import ClienteCreate, ClienteRead, ClienteUpdate

router = APIRouter(
    prefix="/clientes",
    tags=["Clientes"],
    dependencies=[Depends(get_current_empresa)],
)


@router.post("", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
def create_cliente(
    dados: ClienteCreate,
    empresa: CurrentEmpresa,
    service: ClienteServiceDep,
):
    return service.criar(empresa.id, dados)


@router.get("", response_model=list[ClienteRead])
def list_clientes(
    empresa: CurrentEmpresa,
    service: ClienteServiceDep,
    busca: str | None = Query(default=None, min_length=1, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return service.listar(empresa.id, busca=busca, limit=limit, offset=offset)


@router.get("/{cliente_id}", response_model=ClienteRead)
def read_cliente(
    cliente_id: UUID,
    empresa: CurrentEmpresa,
    service: ClienteServiceDep,
):
    return service.obter(empresa.id, cliente_id)


@router.patch("/{cliente_id}", response_model=ClienteRead)
def update_cliente(
    cliente_id: UUID,
    dados: ClienteUpdate,
    empresa: CurrentEmpresa,
    service: ClienteServiceDep,
):
    return service.atualizar(empresa.id, cliente_id, dados)


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cliente(
    cliente_id: UUID,
    empresa: CurrentEmpresa,
    service: ClienteServiceDep,
):
    """Remove o cliente (bloqueado pelo banco caso possua orçamentos vinculados)."""
    service.deletar(empresa.id, cliente_id)
