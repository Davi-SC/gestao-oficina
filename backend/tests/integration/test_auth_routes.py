from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import decode_access_token, verify_password
from app.models import Empresa
from app.repositories.empresa_repository import EmpresaRepository

pytestmark = pytest.mark.integration

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"


def _register_payload(**overrides) -> dict:
    base = {
        "nome": "  Oficina Alfa  ",
        "cnpj": "11.222.333/0001-81",
        "email": "Contato@OficinaAlfa.com.br",
        "telefone": "(11) 99999-8888",
        "endereco": "Rua A, 123",
        "senha": "senha_super_segura",
    }
    base.update(overrides)
    return base


def test_register_empresa_sucesso_e_salva_hash_argon2(
    api_client: TestClient,
    db_session: Session,
) -> None:
    response = api_client.post(REGISTER_URL, json=_register_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["nome"] == "Oficina Alfa"
    assert body["cnpj"] == "11222333000181"
    assert body["email"] == "contato@oficinaalfa.com.br"
    assert body["telefone"] == "+5511999998888"
    assert body["ativa"] is True
    assert "senha" not in body
    assert "senha_hash" not in body

    empresa_db = EmpresaRepository(db_session).get_by_email("contato@oficinaalfa.com.br")
    assert empresa_db is not None
    assert empresa_db.senha_hash != "senha_super_segura"
    assert verify_password("senha_super_segura", empresa_db.senha_hash) is True


def test_register_rejeita_email_duplicado(api_client: TestClient) -> None:
    assert api_client.post(REGISTER_URL, json=_register_payload()).status_code == 201

    resp = api_client.post(
        REGISTER_URL,
        json=_register_payload(cnpj="12.ABC.345/01DE-35"),
    )
    assert resp.status_code == 409
    assert resp.json()["code"] == "conflict"


def test_register_rejeita_cnpj_duplicado(api_client: TestClient) -> None:
    assert api_client.post(REGISTER_URL, json=_register_payload()).status_code == 201

    resp = api_client.post(
        REGISTER_URL,
        json=_register_payload(email="outro@oficina.com.br"),
    )
    assert resp.status_code == 409
    assert resp.json()["code"] == "conflict"


def test_login_sucesso_retorna_jwt_valido(api_client: TestClient) -> None:
    criada = api_client.post(REGISTER_URL, json=_register_payload()).json()

    resp = api_client.post(
        LOGIN_URL,
        data={
            "username": "contato@oficinaalfa.com.br",
            "password": "senha_super_segura",
        },
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert str(decode_access_token(body["access_token"])) == criada["id"]


def test_login_senha_incorreta_retorna_401(api_client: TestClient) -> None:
    api_client.post(REGISTER_URL, json=_register_payload())

    resp = api_client.post(
        LOGIN_URL,
        data={"username": "contato@oficinaalfa.com.br", "password": "senha_errada"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"
    assert resp.headers.get("www-authenticate") == "Bearer"


def test_login_email_inexistente_retorna_401(api_client: TestClient) -> None:
    resp = api_client.post(
        LOGIN_URL,
        data={"username": "naoexiste@oficina.com.br", "password": "senha_super_segura"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"


def test_login_empresa_inativa_retorna_401(
    api_client: TestClient,
    empresa_factory: Callable[..., Empresa],
) -> None:
    empresa = empresa_factory(ativa=False, senha="senha_super_segura")

    resp = api_client.post(
        LOGIN_URL,
        data={"username": empresa.email, "password": "senha_super_segura"},
    )
    assert resp.status_code == 401
    assert resp.json()["code"] == "invalid_credentials"
