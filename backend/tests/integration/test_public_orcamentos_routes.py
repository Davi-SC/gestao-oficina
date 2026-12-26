from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Cliente, Empresa

pytestmark = pytest.mark.integration

ORCAMENTOS_URL = "/api/v1/orcamentos"
PUBLIC_URL = "/api/v1/public/orcamentos"


def _criar_orcamento(
    api_client: TestClient,
    db_session: Session,
    empresa: Empresa,
    headers: dict[str, str],
    *,
    permite_renegociacao: bool = True,
) -> dict:
    cliente = Cliente(empresa_id=empresa.id, nome="Carlos", telefone="+5511977776666")
    db_session.add(cliente)
    db_session.commit()
    db_session.refresh(cliente)

    resp = api_client.post(
        ORCAMENTOS_URL,
        headers=headers,
        json={
            "cliente_id": str(cliente.id),
            "ativo_descricao": "VW Gol 2019",
            "permite_renegociacao": permite_renegociacao,
            "desconto_cents": 0,
            "itens": [
                {"nome": "Troca de pastilhas", "quantidade": 1, "valor_unitario_cents": 20000}
            ],
        },
    )
    assert resp.status_code == 201
    return resp.json()


def test_public_read_token_valido_e_invalido(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    criado = _criar_orcamento(api_client, db_session, empresa, headers)

    # Sem header de auth!
    resp = api_client.get(f"{PUBLIC_URL}/{criado['token_acesso']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["valor_total_cents"] == 20000
    assert body["status_orcamento"] == "aberto"
    assert len(body["itens"]) == 1
    assert "token_acesso" not in body
    assert "empresa_id" not in body
    assert "cliente_id" not in body

    assert api_client.get(f"{PUBLIC_URL}/token-inexistente").status_code == 404


def test_public_aprovar_e_bloquear_segunda_aprovacao(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    criado = _criar_orcamento(api_client, db_session, empresa, headers)
    token = criado["token_acesso"]

    resp = api_client.post(f"{PUBLIC_URL}/{token}/aprovar")
    assert resp.status_code == 200
    assert resp.json()["status_orcamento"] == "aprovado"

    # Já aprovado: tentar aprovar ou recusar novamente -> 409
    assert api_client.post(f"{PUBLIC_URL}/{token}/aprovar").status_code == 409
    assert api_client.post(f"{PUBLIC_URL}/{token}/recusar").status_code == 409


def test_public_recusar_cancela_orcamento(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    criado = _criar_orcamento(api_client, db_session, empresa, headers)
    token = criado["token_acesso"]

    resp = api_client.post(f"{PUBLIC_URL}/{token}/recusar")
    assert resp.status_code == 200
    assert resp.json()["status_orcamento"] == "cancelado"


def test_public_renegociacao_bloqueada_quando_flag_false(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)
    criado = _criar_orcamento(
        api_client, db_session, empresa, headers, permite_renegociacao=False
    )

    resp = api_client.post(
        f"{PUBLIC_URL}/{criado['token_acesso']}/renegociacoes",
        json={"descricao": "Pode dar desconto?"},
    )
    assert resp.status_code == 403
    assert resp.json()["code"] == "operation_not_allowed"


def test_fluxo_completo_renegociacao_contraproposta_aprovacao_e_finalizacao(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)
    headers_b = auth_headers_factory(empresa_b)

    criado = _criar_orcamento(api_client, db_session, empresa_a, headers_a)
    orc_id = criado["id"]
    token = criado["token_acesso"]

    # Empresa não pode contrapropor enquanto orçamento está apenas 'aberto' -> 409
    resp_cedo = api_client.post(
        f"{ORCAMENTOS_URL}/{orc_id}/renegociacoes",
        headers=headers_a,
        json={"descricao": "Contraproposta prematura"},
    )
    assert resp_cedo.status_code == 409

    # 1. Cliente solicita renegociação via token público
    resp_cli = api_client.post(
        f"{PUBLIC_URL}/{token}/renegociacoes",
        json={
            "descricao": "Conseguem fazer por R$ 180 à vista?",
            "justificativa": "Pagamento no PIX",
            "valor_proposto_cents": 18000,
        },
    )
    assert resp_cli.status_code == 201
    assert resp_cli.json()["autor"] == "cliente"
    assert resp_cli.json()["valor_proposto_cents"] == 18000

    # 2. Empresa A edita o desconto e envia contraproposta
    api_client.patch(
        f"{ORCAMENTOS_URL}/{orc_id}",
        headers=headers_a,
        json={"desconto_cents": 1500},
    )
    resp_emp = api_client.post(
        f"{ORCAMENTOS_URL}/{orc_id}/renegociacoes",
        headers=headers_a,
        json={
            "descricao": "Fechamos por R$ 185 no PIX.",
            "valor_proposto_cents": 18500,
        },
    )
    assert resp_emp.status_code == 201
    assert resp_emp.json()["autor"] == "empresa"

    # Isolamento multi-tenant na listagem de renegociações
    assert (
        api_client.get(f"{ORCAMENTOS_URL}/{orc_id}/renegociacoes", headers=headers_b).status_code
        == 404
    )
    renegociacoes = api_client.get(
        f"{ORCAMENTOS_URL}/{orc_id}/renegociacoes", headers=headers_a
    ).json()
    assert [r["autor"] for r in renegociacoes] == ["cliente", "empresa"]

    # 3. Cliente vê o novo total pelo mesmo link público e aprova
    visao_publica = api_client.get(f"{PUBLIC_URL}/{token}").json()
    assert visao_publica["valor_total_cents"] == 18500
    assert visao_publica["status_orcamento"] == "em_renegociacao"

    resp_aprov = api_client.post(f"{PUBLIC_URL}/{token}/aprovar")
    assert resp_aprov.status_code == 200
    assert resp_aprov.json()["status_orcamento"] == "aprovado"

    # 4. Empresa finaliza o orçamento
    resp_fin = api_client.post(f"{ORCAMENTOS_URL}/{orc_id}/finalizar", headers=headers_a)
    assert resp_fin.status_code == 200
    assert resp_fin.json()["status_orcamento"] == "finalizado"

    # 5. Timeline completa no histórico
    historico = api_client.get(f"{ORCAMENTOS_URL}/{orc_id}/historico", headers=headers_a).json()
    assert [h["tipo_evento"] for h in historico] == [
        "criado",
        "renegociacao_solicitada",
        "editado",
        "contraproposta",
        "aprovado",
        "finalizado",
    ]
