from datetime import UTC, date, datetime
from types import SimpleNamespace
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.enums import StatusOrcamento
from app.schemas import (
    ClienteCreate,
    EmpresaCreate,
    EmpresaRead,
    ItemOrcamentoCreate,
    OrcamentoCreate,
    OrcamentoPublicoRead,
    OrcamentoRead,
    RenegociacaoCreate,
)

pytestmark = pytest.mark.unit


def _empresa_payload(**overrides) -> dict:
    base = {
        "nome": "  Oficina Central  ",
        "cnpj": "11.222.333/0001-81",
        "email": "contato@oficina.com.br",
        "telefone": "(11) 99999-8888",
        "endereco": "Rua das Flores, 123",
        "senha": "senha_segura_123",
    }
    base.update(overrides)
    return base


def test_empresa_create_normaliza_campos() -> None:
    empresa = EmpresaCreate(**_empresa_payload())

    assert empresa.nome == "Oficina Central"
    assert empresa.cnpj == "11222333000181"
    assert empresa.telefone == "+5511999998888"
    assert empresa.senha.get_secret_value() == "senha_segura_123"


def test_empresa_create_rejeita_campo_extra() -> None:
    with pytest.raises(ValidationError) as exc_info:
        EmpresaCreate(**_empresa_payload(ativa=False))

    assert any(err["type"] == "extra_forbidden" for err in exc_info.value.errors())


@pytest.mark.parametrize(
    "campo_invalido",
    [
        {"cnpj": "00.000.000/0000-00"},
        {"email": "email-invalido"},
        {"telefone": "1234"},
        {"senha": "curta"},
        {"nome": "   "},
    ],
)
def test_empresa_create_rejeita_dados_invalidos(campo_invalido: dict) -> None:
    with pytest.raises(ValidationError):
        EmpresaCreate(**_empresa_payload(**campo_invalido))


def test_cliente_create_campos_opcionais() -> None:
    cliente = ClienteCreate(nome="João Silva", telefone="11988887777")

    assert cliente.email is None
    assert cliente.endereco is None
    assert cliente.telefone == "+5511988887777"


@pytest.mark.parametrize(
    ("quantidade", "valor_unitario_cents"),
    [
        (0, 1000),
        (-1, 1000),
        (1, -100),
    ],
)
def test_item_orcamento_create_rejeita_valores_invalidos(
    quantidade: int, valor_unitario_cents: int
) -> None:
    with pytest.raises(ValidationError):
        ItemOrcamentoCreate(
            nome="Troca de óleo",
            quantidade=quantidade,
            valor_unitario_cents=valor_unitario_cents,
        )


def test_orcamento_create_exige_ao_menos_um_item() -> None:
    with pytest.raises(ValidationError):
        OrcamentoCreate(
            cliente_id=uuid4(),
            ativo_descricao="Fiat Uno 2015",
            itens=[],
        )


def test_orcamento_create_rejeita_desconto_negativo() -> None:
    with pytest.raises(ValidationError):
        OrcamentoCreate(
            cliente_id=uuid4(),
            ativo_descricao="Fiat Uno 2015",
            desconto_cents=-50,
            itens=[
                ItemOrcamentoCreate(
                    nome="Alinhamento",
                    quantidade=1,
                    valor_unitario_cents=12000,
                )
            ],
        )


def test_renegociacao_create_rejeita_valor_negativo() -> None:
    with pytest.raises(ValidationError):
        RenegociacaoCreate(descricao="Desconto à vista", valor_proposto_cents=-1)


def test_read_schema_rejeita_datetime_naive() -> None:
    agora_naive = datetime.now()  # sem timezone
    with pytest.raises(ValidationError):
        EmpresaRead(
            id=uuid4(),
            nome="Oficina",
            cnpj="11222333000181",
            email="a@b.com",
            telefone="+5511999998888",
            endereco=None,
            ativa=True,
            created_at=agora_naive,
            updated_at=agora_naive,
        )


def test_orcamento_publico_read_omite_dados_internos() -> None:
    agora = datetime.now(UTC)
    orm_fake = SimpleNamespace(
        id=uuid4(),
        cliente_id=uuid4(),
        empresa_id=uuid4(),
        modelo_orcamento_id=None,
        data=date.today(),
        ativo_descricao="Civic 2020",
        status_orcamento=StatusOrcamento.ABERTO,
        valor_total_cents=50000,
        desconto_cents=5000,
        permite_renegociacao=True,
        token_acesso="token-super-secreto",
        itens=[],
        created_at=agora,
        updated_at=agora,
    )

    privado = OrcamentoRead.model_validate(orm_fake)
    publico = OrcamentoPublicoRead.model_validate(orm_fake)
    dados_publicos = publico.model_dump()

    assert privado.token_acesso == "token-super-secreto"
    assert "token_acesso" not in dados_publicos
    assert "empresa_id" not in dados_publicos
    assert "cliente_id" not in dados_publicos
    assert dados_publicos["valor_total_cents"] == 50000
