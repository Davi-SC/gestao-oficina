import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import configure_mappers
from sqlalchemy.schema import CreateTable

from app.models import Base

pytestmark = pytest.mark.unit


def test_todos_os_mappers_e_tabelas_registrados() -> None:
    configure_mappers()

    assert set(Base.metadata.tables.keys()) == {
        "empresas",
        "clientes",
        "modelos_orcamento",
        "orcamentos",
        "itens_orcamento",
        "renegociacoes",
        "historico_orcamento",
    }


def test_ddl_orcamentos_possui_constraints_esperadas() -> None:
    ddl = str(
        CreateTable(Base.metadata.tables["orcamentos"]).compile(
            dialect=postgresql.dialect()
        )
    )

    assert "CONSTRAINT pk_orcamentos PRIMARY KEY (id)" in ddl
    assert "CONSTRAINT ck_orcamentos_valor_total_nao_negativo" in ddl
    assert "CONSTRAINT ck_orcamentos_desconto_nao_negativo" in ddl
    assert "CONSTRAINT ck_orcamentos_status_orcamento" in ddl
    assert "CONSTRAINT uq_orcamentos_token_acesso UNIQUE (token_acesso)" in ddl
    assert "ON DELETE CASCADE" in ddl
    assert "ON DELETE SET NULL" in ddl
