from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.exceptions import CredenciaisInvalidasError
from app.models import Empresa
from app.repositories.empresa_repository import EmpresaRepository
from app.schemas import EmpresaCreate, TokenResponse
from app.services.empresa_service import EmpresaService


class AuthService:
    """Cadastro e autenticação (JWT) de empresas."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.empresa_repo = EmpresaRepository(session)
        self.empresa_service = EmpresaService(session, self.empresa_repo)

    def registrar(self, dados: EmpresaCreate) -> Empresa:
        return self.empresa_service.criar(dados)

    def autenticar(self, email: str, senha: str) -> TokenResponse:
        empresa = self.empresa_repo.get_by_email(email.strip().lower())
        if empresa is None or not verify_password(senha, empresa.senha_hash):
            raise CredenciaisInvalidasError("E-mail ou senha inválidos.")
        if not empresa.ativa:
            raise CredenciaisInvalidasError("Conta inativa.")

        token = create_access_token(empresa.id)
        return TokenResponse(access_token=token)
