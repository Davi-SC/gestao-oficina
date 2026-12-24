from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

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

router = APIRouter(prefix="/orcamentos", tags=["Orçamentos"])


# ---------- Orçamento ----------
@router.post("", response_model=OrcamentoRead, status_code=status.HTTP_201_CREATED)
def create_orcamento(dados: OrcamentoCreate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.get("", response_model=list[OrcamentoRead])
def list_orcamentos(
    status_orcamento: StatusOrcamento | None = Query(default=None, alias="status"),
    cliente_id: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.get("/{orcamento_id}", response_model=OrcamentoRead)
def read_orcamento(orcamento_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.patch("/{orcamento_id}", response_model=OrcamentoRead)
def update_orcamento(orcamento_id: UUID, dados: OrcamentoUpdate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


# ---------- Itens do orçamento ----------
@router.post(
    "/{orcamento_id}/itens",
    response_model=ItemOrcamentoRead,
    status_code=status.HTTP_201_CREATED,
)
def add_item_orcamento(orcamento_id: UUID, dados: ItemOrcamentoCreate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.patch("/{orcamento_id}/itens/{item_id}", response_model=ItemOrcamentoRead)
def update_item_orcamento(orcamento_id: UUID, item_id: UUID, dados: ItemOrcamentoUpdate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.delete("/{orcamento_id}/itens/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item_orcamento(orcamento_id: UUID, item_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


# ---------- Ações / Máquina de estados ----------
@router.post(
    "/{orcamento_id}/renegociacoes",
    response_model=RenegociacaoRead,
    status_code=status.HTTP_201_CREATED,
)
def create_contraproposta_empresa(orcamento_id: UUID, dados: RenegociacaoCreate):
    """Empresa registra uma contraproposta (autor=empresa)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.post("/{orcamento_id}/aceitar-renegociacao", response_model=OrcamentoRead)
def aceitar_renegociacao(orcamento_id: UUID):
    """Transição: em_renegociacao -> aprovado."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.post("/{orcamento_id}/finalizar", response_model=OrcamentoRead)
def finalizar_orcamento(orcamento_id: UUID):
    """Transição: aprovado -> finalizado."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.post("/{orcamento_id}/cancelar", response_model=OrcamentoRead)
def cancelar_orcamento(orcamento_id: UUID):
    """Transição: aberto ou em_renegociacao -> cancelado."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


# ---------- Consultas de histórico e negociações ----------
@router.get("/{orcamento_id}/renegociacoes", response_model=list[RenegociacaoRead])
def list_renegociacoes(orcamento_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.get("/{orcamento_id}/historico", response_model=list[HistoricoOrcamentoRead])
def list_historico_orcamento(orcamento_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")
