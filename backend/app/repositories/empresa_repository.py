from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Empresa


class EmpresaRepository:
    """Camada de acesso a dados de Empresa."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, empresa: Empresa) -> Empresa:
        self.session.add(empresa)
        self.session.flush()
        return empresa

    def get_by_id(self, empresa_id: UUID) -> Empresa | None:
        return self.session.scalar(select(Empresa).where(Empresa.id == empresa_id))

    def get_by_email(self, email: str) -> Empresa | None:
        return self.session.scalar(select(Empresa).where(Empresa.email == email))

    def get_by_cnpj(self, cnpj: str) -> Empresa | None:
        return self.session.scalar(select(Empresa).where(Empresa.cnpj == cnpj))
