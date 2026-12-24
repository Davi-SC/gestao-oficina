from fastapi import APIRouter, HTTPException, status

from app.schemas import OrcamentoPublicoRead, RenegociacaoCreate, RenegociacaoRead

router = APIRouter(prefix="/public/orcamentos", tags=["Público - Orçamentos"])


@router.get("/{token}", response_model=OrcamentoPublicoRead)
def read_orcamento_publico(token: str):
    """Cliente visualiza o orçamento a partir do link público."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.post("/{token}/aprovar", response_model=OrcamentoPublicoRead)
def aprovar_orcamento_publico(token: str):
    """Cliente aprova o orçamento (aberto -> aprovado)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.post("/{token}/recusar", response_model=OrcamentoPublicoRead)
def recusar_orcamento_publico(token: str):
    """Cliente recusa o orçamento (aberto ou em_renegociacao -> cancelado)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")


@router.post(
    "/{token}/renegociacoes",
    response_model=RenegociacaoRead,
    status_code=status.HTTP_201_CREATED,
)
def solicitar_renegociacao_publica(token: str, dados: RenegociacaoCreate):
    """Cliente solicita renegociação/questionamento (autor=cliente, se permitido)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")
