from uuid import UUID

from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session

from app.enums import CategoriaModelo
from app.models import ModeloOrcamento


class ModeloOrcamentoRepository:
    """Acesso a dados de ModeloOrcamento (próprios da empresa + globais públicos)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    @staticmethod
    def _filtro_disponivel(empresa_id: UUID):
        return or_(
            ModeloOrcamento.empresa_id == empresa_id,
            and_(
                ModeloOrcamento.empresa_id.is_(None),
                ModeloOrcamento.publico.is_(True),
            ),
        )

    def create(self, modelo: ModeloOrcamento) -> ModeloOrcamento:
        self.session.add(modelo)
        self.session.flush()
        return modelo

    def get_by_id_disponivel(
        self, empresa_id: UUID, modelo_id: UUID
    ) -> ModeloOrcamento | None:
        stmt = select(ModeloOrcamento).where(
            ModeloOrcamento.id == modelo_id,
            self._filtro_disponivel(empresa_id),
        )
        return self.session.scalar(stmt)

    def list_disponiveis(
        self,
        empresa_id: UUID,
        *,
        categoria: CategoriaModelo | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[ModeloOrcamento]:
        stmt = select(ModeloOrcamento).where(self._filtro_disponivel(empresa_id))
        if categoria is not None:
            stmt = stmt.where(ModeloOrcamento.categoria == categoria)
        stmt = stmt.order_by(ModeloOrcamento.nome.asc()).limit(limit).offset(offset)
        return list(self.session.scalars(stmt).all())

    def delete(self, modelo: ModeloOrcamento) -> None:
        self.session.delete(modelo)
        self.session.flush()
