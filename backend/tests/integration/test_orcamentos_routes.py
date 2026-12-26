from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.enums import CategoriaModelo, StatusOrcamento
from app.models import Cliente, Empresa, ModeloOrcamento, Orcamento

pytestmark = pytest.mark.integration

BASE_URL = "/api/v1/orcamentos"


def _criar_cliente(db_session: Session, empresa: Empresa, nome: str = "João") -> Cliente:
    cliente = Cliente(empresa_id=empresa.id, nome=nome, telefone="+5511988887777")
    db_session.add(cliente)
    db_session.commit()
    db_session.refresh(cliente)
    return cliente


def _criar_modelo(
    db_session: Session,
    empresa: Empresa | None,
    *,
    publico: bool = False,
) -> ModeloOrcamento:
    modelo = ModeloOrcamento(
        empresa_id=empresa.id if empresa else None,
        nome="Modelo Revisão",
        categoria=CategoriaModelo.REVISAO,
        estrutura="secoes: [itens]",
        texto_padrao="Validade 15 dias.",
        publico=publico,
    )
    db_session.add(modelo)
    db_session.commit()
    db_session.refresh(modelo)
    return modelo


def _orcamento_payload(cliente_id: UUID, **overrides) -> dict:
    base = {
        "cliente_id": str(cliente_id),
        "ativo_descricao": "Honda Civic 2020 - Placa ABC-1234",
        "permite_renegociacao": True,
        "desconto_cents": 5000,
        "itens": [
            {
                "nome": "Troca de óleo",
                "descricao": "Óleo 5W30 sintético",
                "quantidade": 2,
                "valor_unitario_cents": 15000,
            },
            {
                "nome": "Filtro de óleo",
                "quantidade": 1,
                "valor_unitario_cents": 5000,
            },
        ],
    }
    base.update(overrides)
    return base


def test_sem_autenticacao_retorna_401(api_client: TestClient) -> None:
    resp = api_client.get(BASE_URL)
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"


def test_create_orcamento_calcula_total_gera_token_e_salva_historico(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    cliente = _criar_cliente(db_session, empresa)
    modelo = _criar_modelo(db_session, empresa)

    resp = api_client.post(
        BASE_URL,
        headers=headers,
        json=_orcamento_payload(cliente.id, modelo_orcamento_id=str(modelo.id)),
    )

    assert resp.status_code == 201
    body = resp.json()
    # Subtotal = (2 * 15000) + (1 * 5000) = 35000; desconto = 5000 -> total = 30000
    assert body["valor_total_cents"] == 30000
    assert body["desconto_cents"] == 5000
    assert body["status_orcamento"] == "aberto"
    assert body["empresa_id"] == str(empresa.id)
    assert body["modelo_orcamento_id"] == str(modelo.id)
    assert len(body["token_acesso"]) >= 32
    assert len(body["itens"]) == 2

    # Histórico inicial registrado com snapshot completo
    hist_resp = api_client.get(f"{BASE_URL}/{body['id']}/historico", headers=headers)
    assert hist_resp.status_code == 200
    historico = hist_resp.json()
    assert len(historico) == 1
    assert historico[0]["tipo_evento"] == "criado"
    assert historico[0]["snapshot_orcamento"]["valor_total_cents"] == 30000


def test_create_orcamento_valida_cliente_modelo_e_desconto(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)

    cliente_a = _criar_cliente(db_session, empresa_a)
    cliente_b = _criar_cliente(db_session, empresa_b)
    modelo_b = _criar_modelo(db_session, empresa_b)

    # Cliente de outra empresa -> 404
    assert (
        api_client.post(
            BASE_URL, headers=headers_a, json=_orcamento_payload(cliente_b.id)
        ).status_code
        == 404
    )

    # Modelo de outra empresa -> 404
    assert (
        api_client.post(
            BASE_URL,
            headers=headers_a,
            json=_orcamento_payload(cliente_a.id, modelo_orcamento_id=str(modelo_b.id)),
        ).status_code
        == 404
    )

    # Desconto maior que subtotal (35000) -> 403
    resp_desc = api_client.post(
        BASE_URL,
        headers=headers_a,
        json=_orcamento_payload(cliente_a.id, desconto_cents=40000),
    )
    assert resp_desc.status_code == 403
    assert resp_desc.json()["code"] == "operation_not_allowed"


def test_list_e_read_orcamentos_com_filtros_e_isolamento(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)
    headers_b = auth_headers_factory(empresa_b)

    cliente_a1 = _criar_cliente(db_session, empresa_a, "Cliente 1")
    cliente_a2 = _criar_cliente(db_session, empresa_a, "Cliente 2")
    cliente_b = _criar_cliente(db_session, empresa_b, "Cliente B")

    orc1 = api_client.post(
        BASE_URL, headers=headers_a, json=_orcamento_payload(cliente_a1.id)
    ).json()
    orc2 = api_client.post(
        BASE_URL, headers=headers_a, json=_orcamento_payload(cliente_a2.id)
    ).json()
    api_client.post(BASE_URL, headers=headers_b, json=_orcamento_payload(cliente_b.id))

    # Cancela orc1 para testar filtro por status
    api_client.post(f"{BASE_URL}/{orc1['id']}/cancelar", headers=headers_a)

    assert len(api_client.get(BASE_URL, headers=headers_a).json()) == 2
    assert len(api_client.get(BASE_URL, headers=headers_b).json()) == 1

    # Filtro por status
    resp_cancelados = api_client.get(BASE_URL, headers=headers_a, params={"status": "cancelado"})
    assert [o["id"] for o in resp_cancelados.json()] == [orc1["id"]]

    # Filtro por cliente_id
    resp_cli = api_client.get(
        BASE_URL, headers=headers_a, params={"cliente_id": str(cliente_a2.id)}
    )
    assert [o["id"] for o in resp_cli.json()] == [orc2["id"]]

    # Isolamento no GET /{id} e GET /{id}/historico
    assert api_client.get(f"{BASE_URL}/{orc2['id']}", headers=headers_b).status_code == 404
    assert (
        api_client.get(f"{BASE_URL}/{orc2['id']}/historico", headers=headers_b).status_code == 404
    )
    assert api_client.get(f"{BASE_URL}/{uuid4()}", headers=headers_a).status_code == 404


def test_update_orcamento_e_crud_itens_recalculam_total_e_registram_historico(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    cliente = _criar_cliente(db_session, empresa)

    criado = api_client.post(
        BASE_URL,
        headers=headers,
        json=_orcamento_payload(cliente.id, desconto_cents=0),
    ).json()
    orc_id = criado["id"]
    item_id = criado["itens"][0]["id"]
    outro_item_id = criado["itens"][1]["id"]
    assert criado["valor_total_cents"] == 35000

    # Atualiza desconto e descrição
    resp_upd = api_client.patch(
        f"{BASE_URL}/{orc_id}",
        headers=headers,
        json={"desconto_cents": 2000, "ativo_descricao": "Civic 2020 revisado"},
    )
    assert resp_upd.status_code == 200
    assert resp_upd.json()["valor_total_cents"] == 33000

    # Adiciona 3º item (+10000 -> total 43000)
    resp_add = api_client.post(
        f"{BASE_URL}/{orc_id}/itens",
        headers=headers,
        json={"nome": "Alinhamento", "quantidade": 1, "valor_unitario_cents": 10000},
    )
    assert resp_add.status_code == 201
    terceiro_id = resp_add.json()["id"]
    total_pos_add = api_client.get(f"{BASE_URL}/{orc_id}", headers=headers).json()
    assert total_pos_add["valor_total_cents"] == 43000

    # Edita 1º item: quantidade 2 -> 1 (-15000 -> total 28000)
    resp_item_upd = api_client.patch(
        f"{BASE_URL}/{orc_id}/itens/{item_id}",
        headers=headers,
        json={"quantidade": 1},
    )
    assert resp_item_upd.status_code == 200
    total_pos_edit = api_client.get(f"{BASE_URL}/{orc_id}", headers=headers).json()
    assert total_pos_edit["valor_total_cents"] == 28000

    # Item inexistente -> 404
    assert (
        api_client.patch(
            f"{BASE_URL}/{orc_id}/itens/{uuid4()}", headers=headers, json={"quantidade": 1}
        ).status_code
        == 404
    )

    # Remove 2º e 3º itens, depois tenta remover o último -> 403
    del_2 = api_client.delete(f"{BASE_URL}/{orc_id}/itens/{outro_item_id}", headers=headers)
    del_3 = api_client.delete(f"{BASE_URL}/{orc_id}/itens/{terceiro_id}", headers=headers)
    assert del_2.status_code == 204
    assert del_3.status_code == 204
    total_pos_del = api_client.get(f"{BASE_URL}/{orc_id}", headers=headers).json()
    assert total_pos_del["valor_total_cents"] == 13000

    resp_ultimo = api_client.delete(f"{BASE_URL}/{orc_id}/itens/{item_id}", headers=headers)
    assert resp_ultimo.status_code == 403
    assert resp_ultimo.json()["code"] == "operation_not_allowed"

    # Histórico registrou criação + todas as edições
    historico = api_client.get(f"{BASE_URL}/{orc_id}/historico", headers=headers).json()
    assert [h["tipo_evento"] for h in historico] == [
        "criado",
        "editado",
        "editado",
        "editado",
        "editado",
        "editado",
    ]


def test_transicoes_empresa_e_bloqueio_de_edicao_apos_aprovacao(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    cliente = _criar_cliente(db_session, empresa)

    criado = api_client.post(
        BASE_URL, headers=headers, json=_orcamento_payload(cliente.id)
    ).json()
    orc_id = criado["id"]

    # Em aberto: não pode finalizar nem aceitar renegociação -> 409
    assert api_client.post(f"{BASE_URL}/{orc_id}/finalizar", headers=headers).status_code == 409
    assert (
        api_client.post(f"{BASE_URL}/{orc_id}/aceitar-renegociacao", headers=headers).status_code
        == 409
    )

    # Coloca em em_renegociacao para testar aceitar-renegociacao -> aprovado -> finalizado
    orc_db = db_session.get(Orcamento, UUID(orc_id))
    assert orc_db is not None
    orc_db.status_orcamento = StatusOrcamento.EM_RENEGOCIACAO
    db_session.commit()

    resp_aceitar = api_client.post(f"{BASE_URL}/{orc_id}/aceitar-renegociacao", headers=headers)
    assert resp_aceitar.status_code == 200
    assert resp_aceitar.json()["status_orcamento"] == "aprovado"

    # Depois de aprovado, edição e cancelamento são bloqueados
    assert (
        api_client.patch(
            f"{BASE_URL}/{orc_id}", headers=headers, json={"ativo_descricao": "Outro"}
        ).status_code
        == 403
    )
    assert api_client.post(f"{BASE_URL}/{orc_id}/cancelar", headers=headers).status_code == 409

    # Finalizar: aprovado -> finalizado
    resp_fin = api_client.post(f"{BASE_URL}/{orc_id}/finalizar", headers=headers)
    assert resp_fin.status_code == 200
    assert resp_fin.json()["status_orcamento"] == "finalizado"

    # Histórico completo em ordem cronológica
    historico = api_client.get(f"{BASE_URL}/{orc_id}/historico", headers=headers).json()
    assert [h["tipo_evento"] for h in historico] == ["criado", "aprovado", "finalizado"]
