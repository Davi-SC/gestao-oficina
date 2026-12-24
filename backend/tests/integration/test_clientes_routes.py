from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.enums import StatusOrcamento
from app.models import Empresa, Orcamento

pytestmark = pytest.mark.integration

BASE_URL = "/api/v1/clientes"


def _cliente_payload(**overrides) -> dict:
    base = {
        "nome": "  Maria Souza  ",
        "telefone": "(11) 98765-4321",
        "email": "maria@exemplo.com",
        "endereco": "Av. Paulista, 1000",
    }
    base.update(overrides)
    return base


def test_sem_autenticacao_retorna_401(client: TestClient) -> None:
    response = client.get(BASE_URL)

    assert response.status_code == 401
    assert response.json()["code"] == "invalid_credentials"
    assert response.headers.get("www-authenticate") == "Bearer"


def test_create_cliente_sucesso(
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa = empresa_factory()
    client = auth_client_factory(empresa)

    response = client.post(BASE_URL, json=_cliente_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["nome"] == "Maria Souza"
    assert body["telefone"] == "+5511987654321"
    assert body["email"] == "maria@exemplo.com"
    assert body["empresa_id"] == str(empresa.id)
    assert "id" in body
    assert "created_at" in body
    assert "updated_at" in body


def test_create_cliente_rejeita_empresa_id_no_body(
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa = empresa_factory()
    client = auth_client_factory(empresa)

    response = client.post(BASE_URL, json=_cliente_payload(empresa_id=str(uuid4())))

    assert response.status_code == 422


def test_list_clientes_com_busca_paginacao_e_isolamento(
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()

    client_a = auth_client_factory(empresa_a)
    client_a.post(BASE_URL, json=_cliente_payload(nome="Carlos Silva"))
    client_a.post(BASE_URL, json=_cliente_payload(nome="Ana Costa"))
    client_a.post(BASE_URL, json=_cliente_payload(nome="Bruno Silva"))

    client_b = auth_client_factory(empresa_b)
    client_b.post(BASE_URL, json=_cliente_payload(nome="Daniel Silva"))

    # Empresa A só enxerga seus próprios clientes (ordenados por nome)
    client_a = auth_client_factory(empresa_a)
    resp_all = client_a.get(BASE_URL)
    assert resp_all.status_code == 200
    assert [c["nome"] for c in resp_all.json()] == [
        "Ana Costa",
        "Bruno Silva",
        "Carlos Silva",
    ]

    # Busca case-insensitive
    resp_busca = client_a.get(BASE_URL, params={"busca": "silva"})
    assert resp_busca.status_code == 200
    assert [c["nome"] for c in resp_busca.json()] == ["Bruno Silva", "Carlos Silva"]

    # Paginação
    resp_pag = client_a.get(BASE_URL, params={"limit": 1, "offset": 1})
    assert resp_pag.status_code == 200
    assert [c["nome"] for c in resp_pag.json()] == ["Bruno Silva"]


def test_read_cliente_sucesso_404_e_isolamento(
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()

    client_a = auth_client_factory(empresa_a)
    criado = client_a.post(BASE_URL, json=_cliente_payload()).json()

    resp_ok = client_a.get(f"{BASE_URL}/{criado['id']}")
    assert resp_ok.status_code == 200
    assert resp_ok.json()["id"] == criado["id"]

    resp_inexistente = client_a.get(f"{BASE_URL}/{uuid4()}")
    assert resp_inexistente.status_code == 404
    assert resp_inexistente.json()["code"] == "not_found"

    # Empresa B não pode enxergar cliente da Empresa A (404, não 403)
    client_b = auth_client_factory(empresa_b)
    resp_outra_empresa = client_b.get(f"{BASE_URL}/{criado['id']}")
    assert resp_outra_empresa.status_code == 404
    assert resp_outra_empresa.json()["code"] == "not_found"


def test_update_cliente_parcial_e_isolamento(
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()

    client_a = auth_client_factory(empresa_a)
    criado = client_a.post(BASE_URL, json=_cliente_payload()).json()

    resp = client_a.patch(
        f"{BASE_URL}/{criado['id']}",
        json={"nome": "Maria Oliveira"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["nome"] == "Maria Oliveira"
    # Campos não enviados permanecem intactos
    assert body["email"] == "maria@exemplo.com"
    assert body["telefone"] == "+5511987654321"

    client_b = auth_client_factory(empresa_b)
    resp_b = client_b.patch(f"{BASE_URL}/{criado['id']}", json={"nome": "Hack"})
    assert resp_b.status_code == 404


def test_delete_cliente_sucesso_e_isolamento(
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()

    client_a = auth_client_factory(empresa_a)
    criado = client_a.post(BASE_URL, json=_cliente_payload()).json()

    # Empresa B não consegue deletar cliente da Empresa A
    client_b = auth_client_factory(empresa_b)
    assert client_b.delete(f"{BASE_URL}/{criado['id']}").status_code == 404

    # Empresa A consegue deletar
    client_a = auth_client_factory(empresa_a)
    resp_del = client_a.delete(f"{BASE_URL}/{criado['id']}")
    assert resp_del.status_code == 204
    assert client_a.get(f"{BASE_URL}/{criado['id']}").status_code == 404


def test_delete_cliente_com_orcamento_retorna_409(
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_client_factory: Callable[[Empresa], TestClient],
) -> None:
    empresa = empresa_factory()
    client = auth_client_factory(empresa)

    criado = client.post(BASE_URL, json=_cliente_payload()).json()

    orcamento = Orcamento(
        empresa_id=empresa.id,
        cliente_id=UUID(criado["id"]),
        valor_total_cents=15000,
        status_orcamento=StatusOrcamento.ABERTO,
    )
    db_session.add(orcamento)
    db_session.commit()

    resp = client.delete(f"{BASE_URL}/{criado['id']}")
    assert resp.status_code == 409
    assert resp.json()["code"] == "conflict"
