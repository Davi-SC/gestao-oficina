from uuid import UUID

from sqlalchemy.orm import Session

from app.enums import CategoriaModelo
from app.exceptions import NaoEncontradoError, OperacaoNaoPermitidaError
from app.models import ModeloOrcamento
from app.repositories.modelo_orcamento_repository import ModeloOrcamentoRepository
from app.schemas import ModeloOrcamentoCreate, ModeloOrcamentoUpdate


class ModeloOrcamentoService:
    """Regras de negócio e controle transacional para Modelos de Orçamento."""

    def __init__(
        self, session: Session, repo: ModeloOrcamentoRepository | None = None
    ) -> None:
        self.session = session
        self.repo = repo or ModeloOrcamentoRepository(session)

    def criar(self, empresa_id: UUID, dados: ModeloOrcamentoCreate) -> ModeloOrcamento:
        modelo = ModeloOrcamento(empresa_id=empresa_id, **dados.model_dump())
        self.repo.create(modelo)
        self.session.commit()
        self.session.refresh(modelo)
        return modelo

    def obter(self, empresa_id: UUID, modelo_id: UUID) -> ModeloOrcamento:
        modelo = self.repo.get_by_id_disponivel(empresa_id, modelo_id)
        if modelo is None:
            raise NaoEncontradoError("Modelo de orçamento não encontrado.")
        return modelo

    def listar(
        self,
        empresa_id: UUID,
        *,
        categoria: CategoriaModelo | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ModeloOrcamento]:
        return self.repo.list_disponiveis(
            empresa_id,
            categoria=categoria,
            limit=limit,
            offset=offset,
        )

    def atualizar(
        self,
        empresa_id: UUID,
        modelo_id: UUID,
        dados: ModeloOrcamentoUpdate,
    ) -> ModeloOrcamento:
        modelo = self.obter(empresa_id, modelo_id)
        if modelo.empresa_id is None:
            raise OperacaoNaoPermitidaError(
                "Modelos globais do sistema não podem ser editados."
            )

        for campo, valor in dados.model_dump(exclude_unset=True).items():
            setattr(modelo, campo, valor)

        self.session.commit()
        self.session.refresh(modelo)
        return modelo

    def deletar(self, empresa_id: UUID, modelo_id: UUID) -> None:
        modelo = self.obter(empresa_id, modelo_id)
        if modelo.empresa_id is None:
            raise OperacaoNaoPermitidaError(
                "Modelos globais do sistema não podem ser removidos."
            )

        self.repo.delete(modelo)
        self.session.commit()
