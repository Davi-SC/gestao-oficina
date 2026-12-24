import os
from collections.abc import Callable, Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/gestao_oficina_test",
)

# Garante que settings carregue mesmo em ambientes sem .env (ex.: CI)
os.environ.setdefault("DATABASE_URL", TEST_DATABASE_URL)
os.environ.setdefault("SECRET_KEY", "test-secret-key-with-at-least-32-bytes-for-hs256")

from app.core.database import get_session  # noqa: E402
from app.core.security import create_access_token, hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, Empresa  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    """Cliente HTTP sem overrides (usado em testes unitários)."""
    return TestClient(app)


@pytest.fixture(scope="session")
def db_engine() -> Iterator[Engine]:
    """Engine do PostgreSQL de testes (cria o schema uma vez por execução do pytest)."""
    engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Iterator[Session]:
    """Sessão isolada por teste usando transação externa + savepoint (rollback automático)."""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = Session(
        bind=connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def api_client(db_session: Session) -> Iterator[TestClient]:
    """TestClient conectado à sessão de teste, SEM mascarar autenticação (JWT real)."""

    def _override_session() -> Iterator[Session]:
        yield db_session

    app.dependency_overrides[get_session] = _override_session
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def empresa_factory(db_session: Session) -> Callable[..., Empresa]:
    """Cria e persiste uma Empresa com senha real em hash Argon2."""
    contador = 0

    def _criar(*, senha: str = "senha_segura_123", **overrides) -> Empresa:
        nonlocal contador
        contador += 1
        dados = {
            "id": uuid4(),
            "nome": f"Oficina {contador}",
            "email": f"oficina{contador}@teste.com",
            "cnpj": f"{contador:014d}",
            "telefone": "+5511999998888",
            "endereco": "Rua Teste, 100",
            "senha_hash": hash_password(senha),
            "ativa": True,
        }
        dados.update(overrides)
        empresa = Empresa(**dados)
        db_session.add(empresa)
        db_session.commit()
        db_session.refresh(empresa)
        return empresa

    return _criar


@pytest.fixture
def auth_headers_factory() -> Callable[[Empresa], dict[str, str]]:
    """Gera o header Authorization com JWT real assinado para a empresa informada."""

    def _headers(empresa: Empresa) -> dict[str, str]:
        token = create_access_token(empresa.id)
        return {"Authorization": f"Bearer {token}"}

    return _headers
