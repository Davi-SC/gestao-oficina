from collections.abc import Callable
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.models import Empresa

pytestmark = pytest.mark.integration

ME_URL = "/api/v1/empresas/me"


def test_me_sem_token_retorna_401(api_client: TestClient) -> None:
    resp = api_client.get(ME_URL)

    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"
    assert resp.headers.get("www-authenticate") == "Bearer"


def test_me_com_token_expirado_retorna_401(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
) -> None:
    empresa = empresa_factory()
    token_expirado = create_access_token(empresa.id, expires_delta=timedelta(seconds=-1))

    resp = api_client.get(ME_URL, headers={"Authorization": f"Bearer {token_expirado}"})
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"


def test_me_empresa_desativada_apos_login_retorna_401(
    api_client: TestClient,
    db_session: Session,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)

    empresa.ativa = False
    db_session.commit()

    resp = api_client.get(ME_URL, headers=headers)
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"


def test_read_me_sucesso(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory(nome="Oficina Modelo")
    headers = auth_headers_factory(empresa)

    resp = api_client.get(ME_URL, headers=headers)

    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == str(empresa.id)
    assert body["nome"] == "Oficina Modelo"
    assert body["email"] == empresa.email
    assert "senha_hash" not in body


def test_update_me_parcial_sucesso(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory(nome="Oficina Antiga", endereco="Rua Antiga, 1")
    headers = auth_headers_factory(empresa)

    resp = api_client.patch(
        ME_URL,
        headers=headers,
        json={"nome": "Oficina Nova", "email": "Novo@Oficina.com"},
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["nome"] == "Oficina Nova"
    assert body["email"] == "novo@oficina.com"
    assert body["endereco"] == "Rua Antiga, 1"


def test_update_me_rejeita_email_de_outra_empresa(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa_a = empresa_factory()
    empresa_b = empresa_factory()
    headers_a = auth_headers_factory(empresa_a)

    resp = api_client.patch(ME_URL, headers=headers_a, json={"email": empresa_b.email})

    assert resp.status_code == 409
    assert resp.json()["code"] == "conflict"


def test_update_me_rejeita_campos_proibidos(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
    auth_headers_factory: Callable[[Empresa], dict[str, str]],
) -> None:
    empresa = empresa_factory()
    headers = auth_headers_factory(empresa)

    resp = api_client.patch(ME_URL, headers=headers, json={"cnpj": "11.222.333/0001-81"})
    assert resp.status_code == 422
