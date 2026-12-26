from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import (
    CurrentEmpresa,
    OrcamentoServiceDep,
    get_current_user,
)
from app.enums import StatusOrcamento
from app.schemas import (
    HistoricoOrcamentoRead,
    ItemOrcamentoCreate,
    ItemOrcamentoRead,
    ItemOrcamentoUpdate,
    OrcamentoCreate,
    OrcamentoRead,
    OrcamentoUpdate,
    RenegociacaoCreate,
    RenegociacaoRead,
)

router = APIRouter(
    prefix="/orcamentos",
    tags=["Orçamentos"],
    dependencies=[Depends(get_current_user)],
)


# ---------- Orçamento ----------
@router.post("", response_model=OrcamentoRead, status_code=status.HTTP_201_CREATED)
def create_orcamento(
    dados: OrcamentoCreate,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.criar(empresa.id, dados)


@router.get("", response_model=list[OrcamentoRead])
def list_orcamentos(
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
    status_orcamento: StatusOrcamento | None = Query(default=None, alias="status"),
    cliente_id: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    return service.listar(
        empresa.id,
        status_orcamento=status_orcamento,
        cliente_id=cliente_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{orcamento_id}", response_model=OrcamentoRead)
def read_orcamento(
    orcamento_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.obter(empresa.id, orcamento_id)


@router.patch("/{orcamento_id}", response_model=OrcamentoRead)
def update_orcamento(
    orcamento_id: UUID,
    dados: OrcamentoUpdate,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.atualizar(empresa.id, orcamento_id, dados)


# ---------- Itens do orçamento ----------
@router.post(
    "/{orcamento_id}/itens",
    response_model=ItemOrcamentoRead,
    status_code=status.HTTP_201_CREATED,
)
def add_item_orcamento(
    orcamento_id: UUID,
    dados: ItemOrcamentoCreate,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.adicionar_item(empresa.id, orcamento_id, dados)


@router.patch("/{orcamento_id}/itens/{item_id}", response_model=ItemOrcamentoRead)
def update_item_orcamento(
    orcamento_id: UUID,
    item_id: UUID,
    dados: ItemOrcamentoUpdate,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.atualizar_item(empresa.id, orcamento_id, item_id, dados)


@router.delete("/{orcamento_id}/itens/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item_orcamento(
    orcamento_id: UUID,
    item_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    service.remover_item(empresa.id, orcamento_id, item_id)


# ---------- Ações / Máquina de estados ----------
@router.post(
    "/{orcamento_id}/renegociacoes",
    response_model=RenegociacaoRead,
    status_code=status.HTTP_201_CREATED,
)
def create_contraproposta_empresa(
    orcamento_id: UUID,
    dados: RenegociacaoCreate,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    """Empresa registra uma contraproposta (autor=empresa)."""
    return service.criar_contraproposta_empresa(empresa.id, orcamento_id, dados)


@router.post("/{orcamento_id}/aceitar-renegociacao", response_model=OrcamentoRead)
def aceitar_renegociacao(
    orcamento_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    """Transição: em_renegociacao -> aprovado."""
    return service.aceitar_renegociacao(empresa.id, orcamento_id)


@router.post("/{orcamento_id}/finalizar", response_model=OrcamentoRead)
def finalizar_orcamento(
    orcamento_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    """Transição: aprovado -> finalizado."""
    return service.finalizar(empresa.id, orcamento_id)


@router.post("/{orcamento_id}/cancelar", response_model=OrcamentoRead)
def cancelar_orcamento(
    orcamento_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    """Transição: aberto ou em_renegociacao -> cancelado."""
    return service.cancelar(empresa.id, orcamento_id)


# ---------- Consultas de histórico e negociações ----------
@router.get("/{orcamento_id}/renegociacoes", response_model=list[RenegociacaoRead])
def list_renegociacoes(
    orcamento_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.listar_renegociacoes(empresa.id, orcamento_id)


@router.get("/{orcamento_id}/historico", response_model=list[HistoricoOrcamentoRead])
def list_historico_orcamento(
    orcamento_id: UUID,
    empresa: CurrentEmpresa,
    service: OrcamentoServiceDep,
):
    return service.listar_historico(empresa.id, orcamento_id)
