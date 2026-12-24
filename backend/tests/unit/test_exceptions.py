import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.exceptions import (
    AppError,
    ConflitoError,
    CredenciaisInvalidasError,
    NaoEncontradoError,
    OperacaoNaoPermitidaError,
    TransicaoInvalidaError,
    register_exception_handlers,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("exc_cls", "expected_status", "expected_code"),
    [
        (AppError, 400, "app_error"),
        (NaoEncontradoError, 404, "not_found"),
        (ConflitoError, 409, "conflict"),
        (CredenciaisInvalidasError, 401, "invalid_credentials"),
        (TransicaoInvalidaError, 409, "invalid_transition"),
        (OperacaoNaoPermitidaError, 403, "operation_not_allowed"),
    ],
)
def test_exception_handler_converte_erros_de_dominio(
    exc_cls: type[AppError],
    expected_status: int,
    expected_code: str,
) -> None:
    test_app = FastAPI()
    register_exception_handlers(test_app)

    @test_app.get("/erro-padrao")
    def rota_erro_padrao() -> None:
        raise exc_cls()

    @test_app.get("/erro-customizado")
    def rota_erro_customizado() -> None:
        raise exc_cls("Mensagem específica")

    test_client = TestClient(test_app)

    resp_padrao = test_client.get("/erro-padrao")
    assert resp_padrao.status_code == expected_status
    assert resp_padrao.json() == {"detail": exc_cls.default_message, "code": expected_code}

    if expected_status == 401:
        assert resp_padrao.headers.get("www-authenticate") == "Bearer"
    else:
        assert "www-authenticate" not in resp_padrao.headers

    resp_custom = test_client.get("/erro-customizado")
    assert resp_custom.status_code == expected_status
    assert resp_custom.json() == {"detail": "Mensagem específica", "code": expected_code}


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
