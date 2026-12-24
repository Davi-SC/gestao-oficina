import secrets
from typing import Any
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import expression

from app.enums import AutorRenegociacao, CategoriaModelo, StatusOrcamento, TipoEvento
from app.models.base import (
    Base,
    CreatedAtMixin,
    DateMixin,
    IdMixin,
    TimestampMixin,
    enum_column,
)


class Empresa(IdMixin, TimestampMixin, Base):
    __tablename__ = "empresas"

    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    cnpj: Mapped[str] = mapped_column(String(14), unique=True)
    telefone: Mapped[str] = mapped_column(String(16))
    endereco: Mapped[str | None] = mapped_column(String(500))
    senha_hash: Mapped[str] = mapped_column(String(255))
    ativa: Mapped[bool] = mapped_column(Boolean, default=True, server_default=expression.true())

    # passive_deletes=True: quem apaga os filhos é o banco (ON DELETE CASCADE),
    # sem o SQLAlchemy carregar cada linha antes.
    clientes: Mapped[list["Cliente"]] = relationship(
        back_populates="empresa", cascade="all, delete-orphan", passive_deletes=True, lazy="raise"
    )
    modelos_orcamento: Mapped[list["ModeloOrcamento"]] = relationship(
        back_populates="empresa", cascade="all, delete-orphan", passive_deletes=True, lazy="raise"
    )
    orcamentos: Mapped[list["Orcamento"]] = relationship(
        back_populates="empresa", cascade="all, delete-orphan", passive_deletes=True, lazy="raise"
    )


class Cliente(IdMixin, TimestampMixin, Base):
    __tablename__ = "clientes"

    nome: Mapped[str] = mapped_column(String(100))
    telefone: Mapped[str] = mapped_column(String(16))
    email: Mapped[str | None] = mapped_column(String(100))
    endereco: Mapped[str | None] = mapped_column(String(500))
    empresa_id: Mapped[UUID] = mapped_column(
        ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )

    empresa: Mapped["Empresa"] = relationship(back_populates="clientes", lazy="raise")
    orcamentos: Mapped[list["Orcamento"]] = relationship(back_populates="cliente", lazy="raise")


class ModeloOrcamento(IdMixin, TimestampMixin, Base):
    __tablename__ = "modelos_orcamento"

    nome: Mapped[str] = mapped_column(String(100))
    categoria: Mapped[CategoriaModelo] = mapped_column(
        enum_column(CategoriaModelo, "categoria_modelo"), index=True
    )
    estrutura: Mapped[str] = mapped_column(Text)
    texto_padrao: Mapped[str] = mapped_column(Text)
    publico: Mapped[bool] = mapped_column(Boolean, default=False)
    empresa_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )

    empresa: Mapped["Empresa | None"] = relationship(
        back_populates="modelos_orcamento", lazy="raise"
    )


class Orcamento(IdMixin, DateMixin, TimestampMixin, Base):
    __tablename__ = "orcamentos"

    # valor_total_cents = soma dos itens - desconto_cents (calculado no service)
    valor_total_cents: Mapped[int] = mapped_column(BigInteger)
    desconto_cents: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    ativo_descricao: Mapped[str | None] = mapped_column(Text)
    status_orcamento: Mapped[StatusOrcamento] = mapped_column(
        enum_column(StatusOrcamento, "status_orcamento"), default=StatusOrcamento.ABERTO
    )
    permite_renegociacao: Mapped[bool] = mapped_column(Boolean, default=False)
    token_acesso: Mapped[str] = mapped_column(
        String(255), unique=True, default=lambda: secrets.token_urlsafe(32)
    )

    cliente_id: Mapped[UUID] = mapped_column(ForeignKey("clientes.id"), index=True)
    empresa_id: Mapped[UUID] = mapped_column(
        ForeignKey("empresas.id", ondelete="CASCADE"), index=True
    )
    modelo_orcamento_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("modelos_orcamento.id", ondelete="SET NULL"), index=True
    )

    empresa: Mapped["Empresa"] = relationship(back_populates="orcamentos", lazy="raise")
    cliente: Mapped["Cliente"] = relationship(back_populates="orcamentos", lazy="raise")
    modelo: Mapped["ModeloOrcamento | None"] = relationship(lazy="raise")
    itens: Mapped[list["ItemOrcamento"]] = relationship(
        back_populates="orcamento",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    renegociacoes: Mapped[list["Renegociacao"]] = relationship(
        back_populates="orcamento", cascade="all, delete-orphan", passive_deletes=True, lazy="raise"
    )
    historico: Mapped[list["HistoricoOrcamento"]] = relationship(
        back_populates="orcamento", cascade="all, delete-orphan", passive_deletes=True, lazy="raise"
    )

    __table_args__ = (
        Index("ix_orcamentos_empresa_id_status", "empresa_id", "status_orcamento"),
        CheckConstraint("valor_total_cents >= 0", name="valor_total_nao_negativo"),
        CheckConstraint("desconto_cents >= 0", name="desconto_nao_negativo"),
    )


class ItemOrcamento(IdMixin, TimestampMixin, Base):
    __tablename__ = "itens_orcamento"

    nome: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[str | None] = mapped_column(Text)
    observacao: Mapped[str | None] = mapped_column(Text)
    valor_unitario_cents: Mapped[int] = mapped_column(BigInteger)
    quantidade: Mapped[int] = mapped_column(Integer)
    orcamento_id: Mapped[UUID] = mapped_column(
        ForeignKey("orcamentos.id", ondelete="CASCADE"), index=True
    )

    orcamento: Mapped["Orcamento"] = relationship(back_populates="itens", lazy="raise")

    __table_args__ = (
        CheckConstraint("quantidade > 0", name="quantidade_positiva"),
        CheckConstraint("valor_unitario_cents >= 0", name="valor_unitario_nao_negativo"),
    )


class Renegociacao(IdMixin, DateMixin, CreatedAtMixin, Base):
    __tablename__ = "renegociacoes"

    autor: Mapped[AutorRenegociacao] = mapped_column(
        enum_column(AutorRenegociacao, "autor_renegociacao")
    )
    descricao: Mapped[str] = mapped_column(Text)
    justificativa: Mapped[str | None] = mapped_column(Text)
    valor_proposto_cents: Mapped[int | None] = mapped_column(BigInteger)
    # O cliente é sempre o do orçamento (orcamento.cliente_id), por isso não repetimos aqui.
    orcamento_id: Mapped[UUID] = mapped_column(
        ForeignKey("orcamentos.id", ondelete="CASCADE"), index=True
    )

    orcamento: Mapped["Orcamento"] = relationship(back_populates="renegociacoes", lazy="raise")

    __table_args__ = (
        CheckConstraint(
            "valor_proposto_cents IS NULL OR valor_proposto_cents >= 0",
            name="valor_proposto_nao_negativo",
        ),
    )


class HistoricoOrcamento(IdMixin, DateMixin, CreatedAtMixin, Base):
    __tablename__ = "historico_orcamento"

    tipo_evento: Mapped[TipoEvento] = mapped_column(enum_column(TipoEvento, "tipo_evento"))
    descricao: Mapped[str] = mapped_column(Text)
    snapshot_orcamento: Mapped[dict[str, Any]] = mapped_column(JSONB)
    orcamento_id: Mapped[UUID] = mapped_column(
        ForeignKey("orcamentos.id", ondelete="CASCADE"), index=True
    )

    orcamento: Mapped["Orcamento"] = relationship(back_populates="historico", lazy="raise")
