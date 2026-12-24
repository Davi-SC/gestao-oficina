from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import ConflitoError, NaoEncontradoError
from app.models import Cliente
from app.repositories.cliente_repository import ClienteRepository
from app.schemas import ClienteCreate, ClienteUpdate


class ClienteService:
    """Regras de negócio e controle transacional para Clientes."""

    def __init__(self, session: Session, repo: ClienteRepository | None = None) -> None:
        self.session = session
        self.repo = repo or ClienteRepository(session)

    def criar(self, empresa_id: UUID, dados: ClienteCreate) -> Cliente:
        cliente = Cliente(empresa_id=empresa_id, **dados.model_dump())
        self.repo.create(cliente)
        self.session.commit()
        self.session.refresh(cliente)
        return cliente

    def obter(self, empresa_id: UUID, cliente_id: UUID) -> Cliente:
        cliente = self.repo.get_by_id(empresa_id, cliente_id)
        if cliente is None:
            raise NaoEncontradoError("Cliente não encontrado.")
        return cliente

    def listar(
        self,
        empresa_id: UUID,
        *,
        busca: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Cliente]:
        return self.repo.list_by_empresa(
            empresa_id,
            busca=busca,
            limit=limit,
            offset=offset,
        )

    def atualizar(self, empresa_id: UUID, cliente_id: UUID, dados: ClienteUpdate) -> Cliente:
        cliente = self.obter(empresa_id, cliente_id)
        campos_atualizados = dados.model_dump(exclude_unset=True)
        for campo, valor in campos_atualizados.items():
            setattr(cliente, campo, valor)
        self.session.commit()
        self.session.refresh(cliente)
        return cliente

    def deletar(self, empresa_id: UUID, cliente_id: UUID) -> None:
        cliente = self.obter(empresa_id, cliente_id)
        try:
            self.repo.delete(cliente)
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise ConflitoError(
                "Não é possível remover um cliente que possui orçamentos vinculados."
            ) from exc
