from fastapi import APIRouter, status

from app.core.dependencies import OrcamentoServiceDep
from app.schemas import OrcamentoPublicoRead, RenegociacaoCreate, RenegociacaoRead

router = APIRouter(prefix="/public/orcamentos", tags=["Público - Orçamentos"])


@router.get("/{token}", response_model=OrcamentoPublicoRead)
def read_orcamento_publico(token: str, service: OrcamentoServiceDep):
    """Cliente visualiza o orçamento a partir do link público."""
    return service.obter_por_token(token)


@router.post("/{token}/aprovar", response_model=OrcamentoPublicoRead)
def aprovar_orcamento_publico(token: str, service: OrcamentoServiceDep):
    """Cliente aprova o orçamento (aberto ou em_renegociacao -> aprovado)."""
    return service.aprovar_por_token(token)


@router.post("/{token}/recusar", response_model=OrcamentoPublicoRead)
def recusar_orcamento_publico(token: str, service: OrcamentoServiceDep):
    """Cliente recusa o orçamento (aberto ou em_renegociacao -> cancelado)."""
    return service.recusar_por_token(token)


@router.post(
    "/{token}/renegociacoes",
    response_model=RenegociacaoRead,
    status_code=status.HTTP_201_CREATED,
)
def solicitar_renegociacao_publica(
    token: str,
    dados: RenegociacaoCreate,
    service: OrcamentoServiceDep,
):
    """Cliente solicita renegociação/questionamento (autor=cliente, se permitido)."""
    return service.solicitar_renegociacao_por_token(token, dados)
