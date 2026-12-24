from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Cliente


class ClienteRepository:
    """Camada de acesso a dados de Cliente (sempre isolada por empresa_id)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, cliente: Cliente) -> Cliente:
        self.session.add(cliente)
        self.session.flush()
        return cliente

    def get_by_id(self, empresa_id: UUID, cliente_id: UUID) -> Cliente | None:
        stmt = select(Cliente).where(
            Cliente.id == cliente_id,
            Cliente.empresa_id == empresa_id,
        )
        return self.session.scalar(stmt)

    def list_by_empresa(
        self,
        empresa_id: UUID,
        *,
        busca: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Cliente]:
        stmt = select(Cliente).where(Cliente.empresa_id == empresa_id)
        if busca:
            stmt = stmt.where(Cliente.nome.ilike(f"%{busca}%"))
        stmt = stmt.order_by(Cliente.nome.asc()).limit(limit).offset(offset)
        return list(self.session.scalars(stmt).all())

    def delete(self, cliente: Cliente) -> None:
        self.session.delete(cliente)
        self.session.flush()
