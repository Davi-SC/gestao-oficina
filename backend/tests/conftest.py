import os

import pytest
from fastapi.testclient import TestClient

# Fallback para rodar testes unitários sem precisar de .env (ex.: CI antes de subir o banco)
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/gestao_oficina_test",
)

from app.main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    """Cliente HTTP em memória para testar endpoints e handlers da API."""
    return TestClient(app)
