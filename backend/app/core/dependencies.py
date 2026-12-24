from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.exceptions import CredenciaisInvalidasError
from app.models import Empresa
from app.services.cliente_service import ClienteService


def get_current_empresa() -> Empresa:
    """Retorna a empresa autenticada via JWT."""
    raise CredenciaisInvalidasError("Autenticação obrigatória.")


def get_cliente_service(
    session: Annotated[Session, Depends(get_session)],
) -> ClienteService:
    """Injeta uma instância de ClienteService com a sessão da requisição."""
    return ClienteService(session)


CurrentEmpresa = Annotated[Empresa, Depends(get_current_empresa)]
ClienteServiceDep = Annotated[ClienteService, Depends(get_cliente_service)]
