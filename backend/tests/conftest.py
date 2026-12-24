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

from app.core.database import get_session  # noqa: E402
from app.core.dependencies import get_current_empresa  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base, Empresa  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    """Cliente HTTP sem overrides (usado em testes unitários e de autenticação)."""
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
def empresa_factory(db_session: Session) -> Callable[..., Empresa]:
    """Cria e persiste uma Empresa válida para testes multi-tenant."""
    contador = 0

    def _criar(**overrides) -> Empresa:
        nonlocal contador
        contador += 1
        dados = {
            "id": uuid4(),
            "nome": f"Oficina {contador}",
            "email": f"oficina{contador}@teste.com",
            "cnpj": f"{contador:014d}",
            "telefone": "+5511999998888",
            "endereco": "Rua Teste, 100",
            "senha_hash": "hash-fake-teste",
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
def auth_client_factory(db_session: Session) -> Iterator[Callable[[Empresa], TestClient]]:
    """Retorna um TestClient autenticado como a empresa informada, limpando overrides ao final."""

    def _criar(empresa: Empresa) -> TestClient:
        def _override_session() -> Iterator[Session]:
            yield db_session

        app.dependency_overrides[get_session] = _override_session
        app.dependency_overrides[get_current_empresa] = lambda: empresa
        return TestClient(app)

    yield _criar
    app.dependency_overrides.clear()
