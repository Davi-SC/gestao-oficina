from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.exceptions import ConflitoError
from app.models import Empresa
from app.repositories.empresa_repository import EmpresaRepository
from app.schemas import EmpresaCreate, EmpresaUpdate


class EmpresaService:
    """Regras de negócio e controle transacional para Empresas."""

    def __init__(self, session: Session, repo: EmpresaRepository | None = None) -> None:
        self.session = session
        self.repo = repo or EmpresaRepository(session)

    def criar(self, dados: EmpresaCreate) -> Empresa:
        email = str(dados.email).lower()
        if self.repo.get_by_email(email) is not None:
            raise ConflitoError("Já existe uma empresa cadastrada com este e-mail.")
        if self.repo.get_by_cnpj(dados.cnpj) is not None:
            raise ConflitoError("Já existe uma empresa cadastrada com este CNPJ.")

        empresa = Empresa(
            nome=dados.nome,
            cnpj=dados.cnpj,
            email=email,
            telefone=str(dados.telefone),
            endereco=dados.endereco,
            senha_hash=hash_password(dados.senha.get_secret_value()),
        )
        self.repo.create(empresa)
        self.session.commit()
        self.session.refresh(empresa)
        return empresa

    def atualizar(self, empresa: Empresa, dados: EmpresaUpdate) -> Empresa:
        campos = dados.model_dump(exclude_unset=True)
        if "email" in campos and campos["email"] is not None:
            novo_email = str(campos["email"]).lower()
            existente = self.repo.get_by_email(novo_email)
            if existente is not None and existente.id != empresa.id:
                raise ConflitoError("Já existe uma empresa cadastrada com este e-mail.")
            campos["email"] = novo_email

        for campo, valor in campos.items():
            setattr(empresa, campo, valor)

        self.session.commit()
        self.session.refresh(empresa)
        return empresa
