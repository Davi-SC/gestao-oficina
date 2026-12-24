import pytest

from app.enums import (
    AutorRenegociacao,
    CategoriaModelo,
    StatusOrcamento,
    TipoEvento,
)

pytestmark = pytest.mark.unit


def test_status_orcamento_valores() -> None:
    assert {s.value for s in StatusOrcamento} == {
        "aberto",
        "em_renegociacao",
        "aprovado",
        "cancelado",
        "finalizado",
    }


def test_tipo_evento_valores() -> None:
    assert {t.value for t in TipoEvento} == {
        "criado",
        "editado",
        "aprovado",
        "renegociacao_solicitada",
        "contraproposta",
        "cancelado",
        "finalizado",
    }


def test_categoria_modelo_valores() -> None:
    assert {c.value for c in CategoriaModelo} == {
        "mecanica",
        "funilaria",
        "pintura",
        "eletrica",
        "revisao",
        "outros",
    }


def test_autor_renegociacao_valores() -> None:
    assert {a.value for a in AutorRenegociacao} == {"cliente", "empresa"}
