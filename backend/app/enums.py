from enum import StrEnum


class StatusOrcamento(StrEnum):
    ABERTO = "aberto"
    EM_RENEGOCIACAO = "em_renegociacao"
    APROVADO = "aprovado"
    CANCELADO = "cancelado"
    FINALIZADO = "finalizado"


class TipoEvento(StrEnum):
    CRIADO = "criado"
    EDITADO = "editado"
    APROVADO = "aprovado"
    RENEGOCIACAO_SOLICITADA = "renegociacao_solicitada"
    CONTRAPROPOSTA = "contraproposta"
    CANCELADO = "cancelado"
    FINALIZADO = "finalizado"


class CategoriaModelo(StrEnum):
    MECANICA = "mecanica"
    FUNILARIA = "funilaria"
    PINTURA = "pintura"
    ELETRICA = "eletrica"
    REVISAO = "revisao"
    OUTROS = "outros"


class AutorRenegociacao(StrEnum):
    CLIENTE = "cliente"
    EMPRESA = "empresa"
