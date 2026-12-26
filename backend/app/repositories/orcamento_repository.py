from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.enums import StatusOrcamento
from app.models import HistoricoOrcamento, ItemOrcamento, Orcamento, Renegociacao


class OrcamentoRepository:
    """Acesso a dados do agregado Orçamento (itens, histórico e renegociações)."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, orcamento: Orcamento) -> Orcamento:
        self.session.add(orcamento)
        self.session.flush()
        return orcamento

    def get_by_id(
        self,
        empresa_id: UUID,
        orcamento_id: UUID,
        *,
        load_itens: bool = True,
    ) -> Orcamento | None:
        stmt = select(Orcamento).where(
            Orcamento.id == orcamento_id,
            Orcamento.empresa_id == empresa_id,
        )
        if load_itens:
            stmt = stmt.options(selectinload(Orcamento.itens))
        return self.session.scalar(stmt)

    def get_by_token(self, token: str) -> Orcamento | None:
        stmt = (
            select(Orcamento)
            .where(Orcamento.token_acesso == token)
            .options(selectinload(Orcamento.itens))
        )
        return self.session.scalar(stmt)

    def list_by_empresa(
        self,
        empresa_id: UUID,
        *,
        status_orcamento: StatusOrcamento | None = None,
        cliente_id: UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Orcamento]:
        stmt = (
            select(Orcamento)
            .where(Orcamento.empresa_id == empresa_id)
            .options(selectinload(Orcamento.itens))
        )
        if status_orcamento is not None:
            stmt = stmt.where(Orcamento.status_orcamento == status_orcamento)
        if cliente_id is not None:
            stmt = stmt.where(Orcamento.cliente_id == cliente_id)
        stmt = stmt.order_by(Orcamento.created_at.desc()).limit(limit).offset(offset)
        return list(self.session.scalars(stmt).all())

    def add_item(self, item: ItemOrcamento) -> ItemOrcamento:
        self.session.add(item)
        self.session.flush()
        return item

    def delete_item(self, item: ItemOrcamento) -> None:
        self.session.delete(item)
        self.session.flush()

    def add_historico(self, historico: HistoricoOrcamento) -> HistoricoOrcamento:
        self.session.add(historico)
        self.session.flush()
        return historico

    def list_historico(self, orcamento_id: UUID) -> list[HistoricoOrcamento]:
        stmt = (
            select(HistoricoOrcamento)
            .where(HistoricoOrcamento.orcamento_id == orcamento_id)
            .order_by(HistoricoOrcamento.created_at.asc())
        )
        return list(self.session.scalars(stmt).all())

    def add_renegociacao(self, renegociacao: Renegociacao) -> Renegociacao:
        self.session.add(renegociacao)
        self.session.flush()
        return renegociacao

    def list_renegociacoes(self, orcamento_id: UUID) -> list[Renegociacao]:
        stmt = (
            select(Renegociacao)
            .where(Renegociacao.orcamento_id == orcamento_id)
            .order_by(Renegociacao.created_at.asc())
        )
        return list(self.session.scalars(stmt).all())
