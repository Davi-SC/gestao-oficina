import pytest

from app.enums import StatusOrcamento
from app.exceptions import OperacaoNaoPermitidaError, TransicaoInvalidaError
from app.services.orcamento_state import validar_editavel, validar_transicao

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("atual", "destino"),
    [
        (StatusOrcamento.ABERTO, StatusOrcamento.APROVADO),
        (StatusOrcamento.ABERTO, StatusOrcamento.EM_RENEGOCIACAO),
        (StatusOrcamento.ABERTO, StatusOrcamento.CANCELADO),
        (StatusOrcamento.EM_RENEGOCIACAO, StatusOrcamento.APROVADO),
        (StatusOrcamento.EM_RENEGOCIACAO, StatusOrcamento.EM_RENEGOCIACAO),
        (StatusOrcamento.EM_RENEGOCIACAO, StatusOrcamento.CANCELADO),
        (StatusOrcamento.APROVADO, StatusOrcamento.FINALIZADO),
    ],
)
def test_transicoes_validas(atual: StatusOrcamento, destino: StatusOrcamento) -> None:
    validar_transicao(atual, destino)


@pytest.mark.parametrize(
    ("atual", "destino"),
    [
        (StatusOrcamento.ABERTO, StatusOrcamento.FINALIZADO),
        (StatusOrcamento.ABERTO, StatusOrcamento.ABERTO),
        (StatusOrcamento.EM_RENEGOCIACAO, StatusOrcamento.FINALIZADO),
        (StatusOrcamento.EM_RENEGOCIACAO, StatusOrcamento.ABERTO),
        (StatusOrcamento.APROVADO, StatusOrcamento.CANCELADO),
        (StatusOrcamento.APROVADO, StatusOrcamento.EM_RENEGOCIACAO),
        (StatusOrcamento.CANCELADO, StatusOrcamento.ABERTO),
        (StatusOrcamento.CANCELADO, StatusOrcamento.APROVADO),
        (StatusOrcamento.FINALIZADO, StatusOrcamento.CANCELADO),
        (StatusOrcamento.FINALIZADO, StatusOrcamento.APROVADO),
    ],
)
def test_transicoes_invalidas(atual: StatusOrcamento, destino: StatusOrcamento) -> None:
    with pytest.raises(TransicaoInvalidaError):
        validar_transicao(atual, destino)


@pytest.mark.parametrize(
    "status_atual",
    [StatusOrcamento.ABERTO, StatusOrcamento.EM_RENEGOCIACAO],
)
def test_validar_editavel_permitido(status_atual: StatusOrcamento) -> None:
    validar_editavel(status_atual)


@pytest.mark.parametrize(
    "status_atual",
    [StatusOrcamento.APROVADO, StatusOrcamento.CANCELADO, StatusOrcamento.FINALIZADO],
)
def test_validar_editavel_bloqueado(status_atual: StatusOrcamento) -> None:
    with pytest.raises(OperacaoNaoPermitidaError):
        validar_editavel(status_atual)
