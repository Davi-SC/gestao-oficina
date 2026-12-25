from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.enums import CategoriaModelo, StatusOrcamento
from app.models import Cliente, Empresa, ModeloOrcamento, Orcamento

pytestmark = pytest.mark.integration

BASE_URL = "/api/v1/modelos-orcamento"


def _modelo_payload(**overrides) -> dict:
    base = {
        "nome": "  Revisão 10.000 km  ",
        "categoria": CategoriaModelo.REVISAO.value,
        "estrutura": "itens_padrao: [oleo, filtro]",
        "texto_padrao": "Validade do orçamento: 15 dias.",
        "publico": False,
    }
    base.update(overrides)
    return base


def _criar_modelo_global(
    db_session: Session,
    *,
    nome: str = "Modelo Global Mecânica",
    categoria: CategoriaModelo = CategoriaModelo.MECANICA,
    publico: bool = True,
) -> ModeloOrcamento:
    modelo = ModeloOrcamento(
        nome=nome,
        categoria=categoria,
        estrutura="secoes: [diagnostico, pecas]",
        texto_padrao="Garantia de 90 dias.",
        publico=publico,
        empresa_id=None,
    )
    db_session.add(modelo)
    db_session.commit()
    db_session.refresh(modelo)
    return modelo


def test_sem_autenticacao_retorna_401(api_client: TestClient) -> None:
    resp = api_client.get(BASE_URL)
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"


def test_create_modelo_sucesso_e_rejeita_campo_extra(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)

    resp = api_client.post(BASE_URL, headers=headers, json=_modelo_payload())
    assert resp.status_code == 201
    body = resp.json()
    assert body["nome"] == "Revisão 10.000 km"
    assert body["categoria"] == "revisao"
    assert body["empresa_id"] == str(empresa.id)
    assert body["publico"] is False

    resp_extra = api_client.post(
        BASE_URL,
        headers=headers,
        json=_modelo_payload(empresa_id=str(uuid4())),
    )
    assert resp_extra.status_code == 422


def test_list_modelos_inclui_globais_publicos_filtra_categoria_e_isola_empresas(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)
    headers_b = auth_headers_factory(empresa_b)

    _criar_modelo_global(db_session, nome="Global Mecânica", categoria=CategoriaModelo.MECANICA)
    _criar_modelo_global(
        db_session,
        nome="Global Rascunho",
        categoria=CategoriaModelo.MECANICA,
        publico=False,
    )

    api_client.post(
        BASE_URL,
        headers=headers_a,
        json=_modelo_payload(nome="Alfa Revisão", categoria="revisao"),
    )
    api_client.post(
        BASE_URL,
        headers=headers_a,
        json=_modelo_payload(nome="Beta Mecânica", categoria="mecanica"),
    )
    api_client.post(
        BASE_URL,
        headers=headers_b,
        json=_modelo_payload(nome="Privado Empresa B", categoria="mecanica", publico=True),
    )

    # Empresa A vê seus modelos + global público (nunca global privado nem modelos de B)
    resp_all = api_client.get(BASE_URL, headers=headers_a)
    assert resp_all.status_code == 200
    assert [m["nome"] for m in resp_all.json()] == [
        "Alfa Revisão",
        "Beta Mecânica",
        "Global Mecânica",
    ]

    # Filtro por categoria
    resp_cat = api_client.get(BASE_URL, headers=headers_a, params={"categoria": "mecanica"})
    assert resp_cat.status_code == 200
    assert [m["nome"] for m in resp_cat.json()] == ["Beta Mecânica", "Global Mecânica"]

    # Paginação
    resp_pag = api_client.get(BASE_URL, headers=headers_a, params={"limit": 1, "offset": 1})
    assert resp_pag.status_code == 200
    assert [m["nome"] for m in resp_pag.json()] == ["Beta Mecânica"]


def test_read_modelo_proprio_global_e_isolamento(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)
    headers_b = auth_headers_factory(empresa_b)

    global_pub = _criar_modelo_global(db_session)
    criado_a = api_client.post(BASE_URL, headers=headers_a, json=_modelo_payload()).json()

    assert api_client.get(f"{BASE_URL}/{criado_a['id']}", headers=headers_a).status_code == 200
    assert api_client.get(f"{BASE_URL}/{global_pub.id}", headers=headers_a).status_code == 200
    assert api_client.get(f"{BASE_URL}/{uuid4()}", headers=headers_a).status_code == 404
    assert api_client.get(f"{BASE_URL}/{criado_a['id']}", headers=headers_b).status_code == 404


def test_update_modelo_parcial_bloqueia_global_e_isola_empresas(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)
    headers_b = auth_headers_factory(empresa_b)

    global_pub = _criar_modelo_global(db_session)
    criado_a = api_client.post(BASE_URL, headers=headers_a, json=_modelo_payload()).json()

    resp_ok = api_client.patch(
        f"{BASE_URL}/{criado_a['id']}",
        headers=headers_a,
        json={"nome": "Revisão Completa", "categoria": "eletrica"},
    )
    assert resp_ok.status_code == 200
    assert resp_ok.json()["nome"] == "Revisão Completa"
    assert resp_ok.json()["categoria"] == "eletrica"
    assert resp_ok.json()["texto_padrao"] == "Validade do orçamento: 15 dias."

    # Modelo global não pode ser editado (403)
    resp_global = api_client.patch(
        f"{BASE_URL}/{global_pub.id}",
        headers=headers_a,
        json={"nome": "Alterado"},
    )
    assert resp_global.status_code == 403
    assert resp_global.json()["code"] == "operation_not_allowed"

    # Empresa B não pode editar modelo da Empresa A (404)
    resp_b = api_client.patch(
        f"{BASE_URL}/{criado_a['id']}",
        headers=headers_b,
        json={"nome": "Hack"},
    )
    assert resp_b.status_code == 404


def test_delete_modelo_seta_null_em_orcamento_e_bloqueia_global(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)
    headers_b = auth_headers_factory(empresa_b)

    global_pub = _criar_modelo_global(db_session)
    criado_a = api_client.post(BASE_URL, headers=headers_a, json=_modelo_payload()).json()

    # Vincula um orçamento ao modelo para validar ON DELETE SET NULL
    cliente = Cliente(empresa_id=empresa_a.id, nome="João", telefone="+5511999990000")
    db_session.add(cliente)
    db_session.flush()
    orcamento = Orcamento(
        empresa_id=empresa_a.id,
        cliente_id=cliente.id,
        modelo_orcamento_id=UUID(criado_a["id"]),
        valor_total_cents=25000,
        status_orcamento=StatusOrcamento.ABERTO,
    )
    db_session.add(orcamento)
    db_session.commit()

    # Global -> 403
    assert api_client.delete(f"{BASE_URL}/{global_pub.id}", headers=headers_a).status_code == 403
    # Outra empresa -> 404
    assert api_client.delete(f"{BASE_URL}/{criado_a['id']}", headers=headers_b).status_code == 404

    # Própria empresa -> 204 e orcamento.modelo_orcamento_id vira None
    resp_del = api_client.delete(f"{BASE_URL}/{criado_a['id']}", headers=headers_a)
    assert resp_del.status_code == 204
    assert api_client.get(f"{BASE_URL}/{criado_a['id']}", headers=headers_a).status_code == 404

    db_session.refresh(orcamento)
    assert orcamento.modelo_orcamento_id is None
