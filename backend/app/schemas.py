from datetime import date
from typing import Annotated, Any
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
)
from pydantic_extra_types.phone_numbers import PhoneNumber, PhoneNumberValidator

from app.enums import AutorRenegociacao, CategoriaModelo, StatusOrcamento, TipoEvento
from app.validators import CNPJ

TelefoneBR = Annotated[
    str | PhoneNumber,
    PhoneNumberValidator(
        default_region="BR",
        supported_regions=["BR"],
        number_format="E164",
    ),
]

Nome = Annotated[str, Field(min_length=1, max_length=100)]
Texto = Annotated[str, Field(min_length=1, max_length=500)]


# ---------- Bases ----------
class InputSchema(BaseModel):
    """Entrada da API: rejeita campos desconhecidos."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ReadSchema(BaseModel):
    """Saída da API: permite construir a partir de objetos SQLAlchemy."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID


# ---------- Auth ----------
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Empresa ----------
class EmpresaCreate(InputSchema):
    nome: Nome
    cnpj: CNPJ
    email: EmailStr
    telefone: TelefoneBR
    endereco: Texto | None = None
    senha: SecretStr = Field(min_length=8, max_length=128)


class EmpresaUpdate(InputSchema):
    nome: Nome | None = None
    email: EmailStr | None = None
    telefone: TelefoneBR | None = None
    endereco: Texto | None = None


class EmpresaRead(ReadSchema):
    nome: str
    cnpj: str
    email: EmailStr
    telefone: str
    endereco: str | None
    ativa: bool
    created_at: AwareDatetime
    updated_at: AwareDatetime


# ---------- Cliente ----------
class ClienteCreate(InputSchema):
    nome: Nome
    telefone: TelefoneBR
    email: EmailStr | None = None
    endereco: Texto | None = None

class ClienteUpdate(InputSchema):
    nome: Nome | None = None
    telefone: TelefoneBR | None = None
    email: EmailStr | None = None
    endereco: Texto | None = None


class ClienteRead(ReadSchema):
    empresa_id: UUID
    nome: str
    telefone: str
    email: EmailStr | None
    endereco: str | None
    created_at: AwareDatetime
    updated_at: AwareDatetime


# ---------- Modelo de orçamento ----------
class ModeloOrcamentoCreate(InputSchema):
    nome: Nome
    categoria: CategoriaModelo
    estrutura: str
    texto_padrao: str
    publico: bool = False


class ModeloOrcamentoUpdate(InputSchema):
    nome: Nome | None = None
    categoria: CategoriaModelo | None = None
    estrutura: str | None = None
    texto_padrao: str | None = None
    publico: bool | None = None


class ModeloOrcamentoRead(ReadSchema):
    empresa_id: UUID | None
    nome: str
    categoria: CategoriaModelo
    estrutura: str
    texto_padrao: str
    publico: bool
    created_at: AwareDatetime
    updated_at: AwareDatetime


# ---------- Item de orçamento ----------
class ItemOrcamentoCreate(InputSchema):
    nome: Nome
    descricao: Texto | None = None
    observacao: Texto | None = None
    quantidade: int = Field(gt=0)
    valor_unitario_cents: int = Field(ge=0)


class ItemOrcamentoUpdate(InputSchema):
    nome: Nome | None = None
    descricao: Texto | None = None
    observacao: Texto | None = None
    quantidade: int | None = Field(default=None, gt=0)
    valor_unitario_cents: int | None = Field(default=None, ge=0)


class ItemOrcamentoRead(ReadSchema):
    orcamento_id: UUID
    nome: str
    descricao: str | None
    observacao: str | None
    quantidade: int
    valor_unitario_cents: int


# ---------- Orçamento ----------
class OrcamentoCreate(InputSchema):
    cliente_id: UUID
    modelo_orcamento_id: UUID | None = None
    ativo_descricao: Texto
    permite_renegociacao: bool = False
    desconto_cents: int = Field(default=0, ge=0)
    itens: list[ItemOrcamentoCreate] = Field(min_length=1)


class OrcamentoUpdate(InputSchema):
    ativo_descricao: Texto | None = None
    permite_renegociacao: bool | None = None
    desconto_cents: int | None = Field(default=None, ge=0)


class OrcamentoRead(ReadSchema):
    cliente_id: UUID
    empresa_id: UUID
    modelo_orcamento_id: UUID | None
    data: date
    ativo_descricao: str
    status_orcamento: StatusOrcamento
    valor_total_cents: int
    desconto_cents: int
    permite_renegociacao: bool
    token_acesso: str
    itens: list[ItemOrcamentoRead] = []
    created_at: AwareDatetime
    updated_at: AwareDatetime


class OrcamentoPublicoRead(ReadSchema):
    data: date
    ativo_descricao: str | None
    status_orcamento: StatusOrcamento
    valor_total_cents: int
    desconto_cents: int
    permite_renegociacao: bool
    itens: list[ItemOrcamentoRead] = []

# ---------- Renegociação (registro imutável: sem Update) ----------
class RenegociacaoCreate(InputSchema):
    descricao: Texto
    justificativa: Texto | None = None
    valor_proposto_cents: int | None = Field(default=None, ge=0)


class RenegociacaoRead(ReadSchema):
    orcamento_id: UUID
    autor: AutorRenegociacao
    data: date
    descricao: str
    justificativa: str | None
    valor_proposto_cents: int | None
    created_at: AwareDatetime


# ---------- Histórico (criado só pelo sistema: apenas Read) ----------
class HistoricoOrcamentoRead(ReadSchema):
    orcamento_id: UUID
    data: date
    tipo_evento: TipoEvento
    descricao: str
    snapshot_orcamento: dict[str, Any]
    created_at: AwareDatetime
