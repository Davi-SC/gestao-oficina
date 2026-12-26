from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.core.security import decode_access_token
from app.exceptions import CredenciaisInvalidasError
from app.models import Empresa
from app.repositories.empresa_repository import EmpresaRepository
from app.services.auth_service import AuthService
from app.services.cliente_service import ClienteService
from app.services.empresa_service import EmpresaService
from app.services.modelo_orcamento_service import ModeloOrcamentoService
from app.services.orcamento_service import OrcamentoService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    session: Annotated[Session, Depends(get_session)],
) -> Empresa:
    if not token:
        raise CredenciaisInvalidasError("Autenticação obrigatória.")

    empresa_id = decode_access_token(token)
    empresa = EmpresaRepository(session).get_by_id(empresa_id)
    if empresa is None or not empresa.ativa:
        raise CredenciaisInvalidasError("Credenciais inválidas ou conta inativa.")
    return empresa


# Alias semântico (no domínio atual o usuário autenticado é a Empresa)
get_current_empresa = get_current_user


def get_auth_service(
    session: Annotated[Session, Depends(get_session)],
) -> AuthService:
    return AuthService(session)


def get_empresa_service(
    session: Annotated[Session, Depends(get_session)],
) -> EmpresaService:
    return EmpresaService(session)


def get_cliente_service(
    session: Annotated[Session, Depends(get_session)],
) -> ClienteService:
    return ClienteService(session)


def get_modelo_orcamento_service(
    session: Annotated[Session, Depends(get_session)],
) -> ModeloOrcamentoService:
    return ModeloOrcamentoService(session)


def get_orcamento_service(
    session: Annotated[Session, Depends(get_session)],
) -> OrcamentoService:
    return OrcamentoService(session)


CurrentUser = Annotated[Empresa, Depends(get_current_user)]
CurrentEmpresa = CurrentUser
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
EmpresaServiceDep = Annotated[EmpresaService, Depends(get_empresa_service)]
ClienteServiceDep = Annotated[ClienteService, Depends(get_cliente_service)]
ModeloOrcamentoServiceDep = Annotated[
    ModeloOrcamentoService, Depends(get_modelo_orcamento_service)
]
OrcamentoServiceDep = Annotated[OrcamentoService, Depends(get_orcamento_service)]
