from app.enums import StatusOrcamento
from app.exceptions import OperacaoNaoPermitidaError, TransicaoInvalidaError

# Baseado em docs/state_machine.puml
TRANSICOES_VALIDAS: dict[StatusOrcamento, set[StatusOrcamento]] = {
    StatusOrcamento.ABERTO: {
        StatusOrcamento.APROVADO,
        StatusOrcamento.EM_RENEGOCIACAO,
        StatusOrcamento.CANCELADO,
    },
    StatusOrcamento.EM_RENEGOCIACAO: {
        StatusOrcamento.APROVADO,
        StatusOrcamento.EM_RENEGOCIACAO,
        StatusOrcamento.CANCELADO,
    },
    StatusOrcamento.APROVADO: {
        StatusOrcamento.FINALIZADO,
    },
    StatusOrcamento.CANCELADO: set(),
    StatusOrcamento.FINALIZADO: set(),
}

STATUS_EDITAVEIS: set[StatusOrcamento] = {
    StatusOrcamento.ABERTO,
    StatusOrcamento.EM_RENEGOCIACAO,
}


def validar_transicao(atual: StatusOrcamento, destino: StatusOrcamento) -> None:
    """Valida se a transição de status é permitida pela máquina de estados."""
    if destino not in TRANSICOES_VALIDAS[atual]:
        raise TransicaoInvalidaError(
            f"Não é permitido transicionar orçamento de '{atual.value}' para '{destino.value}'."
        )


def validar_editavel(status_atual: StatusOrcamento) -> None:
    """Bloqueia alterações de dados/itens quando o orçamento não está aberto ou em renegociação."""
    if status_atual not in STATUS_EDITAVEIS:
        raise OperacaoNaoPermitidaError(
            f"Orçamento com status '{status_atual.value}' não pode ser editado."
        )
