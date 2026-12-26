from uuid import UUID

from sqlalchemy.orm import Session

from app.enums import AutorRenegociacao, StatusOrcamento, TipoEvento
from app.exceptions import (
    NaoEncontradoError,
    OperacaoNaoPermitidaError,
    TransicaoInvalidaError,
)
from app.models import HistoricoOrcamento, ItemOrcamento, Orcamento, Renegociacao
from app.repositories.cliente_repository import ClienteRepository
from app.repositories.modelo_orcamento_repository import ModeloOrcamentoRepository
from app.repositories.orcamento_repository import OrcamentoRepository
from app.schemas import (
    ItemOrcamentoCreate,
    ItemOrcamentoUpdate,
    OrcamentoCreate,
    OrcamentoRead,
    OrcamentoUpdate,
    RenegociacaoCreate,
)
from app.services.orcamento_state import validar_editavel, validar_transicao


class OrcamentoService:
    """Regras de negócio, cálculo de totais, máquina de estados e histórico de Orçamentos."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.repo = OrcamentoRepository(session)
        self.cliente_repo = ClienteRepository(session)
        self.modelo_repo = ModeloOrcamentoRepository(session)

    @staticmethod
    def _recalcular_total(orcamento: Orcamento) -> None:
        subtotal = sum(
            item.quantidade * item.valor_unitario_cents for item in orcamento.itens
        )
        if orcamento.desconto_cents > subtotal:
            raise OperacaoNaoPermitidaError(
                "O desconto não pode ser maior que o subtotal dos itens."
            )
        orcamento.valor_total_cents = subtotal - orcamento.desconto_cents

    def _registrar_historico(
        self,
        orcamento: Orcamento,
        tipo_evento: TipoEvento,
        descricao: str,
    ) -> None:
        snapshot = OrcamentoRead.model_validate(orcamento).model_dump(mode="json")
        self.repo.add_historico(
            HistoricoOrcamento(
                orcamento_id=orcamento.id,
                tipo_evento=tipo_evento,
                descricao=descricao,
                snapshot_orcamento=snapshot,
            )
        )

    @staticmethod
    def _encontrar_item(orcamento: Orcamento, item_id: UUID) -> ItemOrcamento:
        for item in orcamento.itens:
            if item.id == item_id:
                return item
        raise NaoEncontradoError("Item do orçamento não encontrado.")

    def criar(self, empresa_id: UUID, dados: OrcamentoCreate) -> Orcamento:
        if self.cliente_repo.get_by_id(empresa_id, dados.cliente_id) is None:
            raise NaoEncontradoError("Cliente não encontrado.")

        if (
            dados.modelo_orcamento_id is not None
            and self.modelo_repo.get_by_id_disponivel(
                empresa_id, dados.modelo_orcamento_id
            )
            is None
        ):
            raise NaoEncontradoError("Modelo de orçamento não encontrado.")

        itens = [ItemOrcamento(**item.model_dump()) for item in dados.itens]
        orcamento = Orcamento(
            empresa_id=empresa_id,
            cliente_id=dados.cliente_id,
            modelo_orcamento_id=dados.modelo_orcamento_id,
            ativo_descricao=dados.ativo_descricao,
            permite_renegociacao=dados.permite_renegociacao,
            desconto_cents=dados.desconto_cents,
            status_orcamento=StatusOrcamento.ABERTO,
            valor_total_cents=0,
            itens=itens,
        )
        self._recalcular_total(orcamento)
        self.repo.create(orcamento)
        self._registrar_historico(orcamento, TipoEvento.CRIADO, "Orçamento criado.")
        self.session.commit()
        return orcamento

    def obter(self, empresa_id: UUID, orcamento_id: UUID) -> Orcamento:
        orcamento = self.repo.get_by_id(empresa_id, orcamento_id)
        if orcamento is None:
            raise NaoEncontradoError("Orçamento não encontrado.")
        return orcamento

    def listar(
        self,
        empresa_id: UUID,
        *,
        status_orcamento: StatusOrcamento | None = None,
        cliente_id: UUID | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Orcamento]:
        return self.repo.list_by_empresa(
            empresa_id,
            status_orcamento=status_orcamento,
            cliente_id=cliente_id,
            limit=limit,
            offset=offset,
        )

    def atualizar(
        self,
        empresa_id: UUID,
        orcamento_id: UUID,
        dados: OrcamentoUpdate,
    ) -> Orcamento:
        orcamento = self.obter(empresa_id, orcamento_id)
        validar_editavel(orcamento.status_orcamento)

        for campo, valor in dados.model_dump(exclude_unset=True).items():
            setattr(orcamento, campo, valor)

        self._recalcular_total(orcamento)
        self.session.flush()
        self._registrar_historico(orcamento, TipoEvento.EDITADO, "Orçamento atualizado.")
        self.session.commit()
        return orcamento

    def adicionar_item(
        self,
        empresa_id: UUID,
        orcamento_id: UUID,
        dados: ItemOrcamentoCreate,
    ) -> ItemOrcamento:
        orcamento = self.obter(empresa_id, orcamento_id)
        validar_editavel(orcamento.status_orcamento)

        item = ItemOrcamento(orcamento_id=orcamento.id, **dados.model_dump())
        orcamento.itens.append(item)
        self._recalcular_total(orcamento)
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.EDITADO, f"Item '{item.nome}' adicionado."
        )
        self.session.commit()
        return item

    def atualizar_item(
        self,
        empresa_id: UUID,
        orcamento_id: UUID,
        item_id: UUID,
        dados: ItemOrcamentoUpdate,
    ) -> ItemOrcamento:
        orcamento = self.obter(empresa_id, orcamento_id)
        validar_editavel(orcamento.status_orcamento)

        item = self._encontrar_item(orcamento, item_id)
        for campo, valor in dados.model_dump(exclude_unset=True).items():
            setattr(item, campo, valor)

        self._recalcular_total(orcamento)
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.EDITADO, f"Item '{item.nome}' atualizado."
        )
        self.session.commit()
        return item

    def remover_item(
        self,
        empresa_id: UUID,
        orcamento_id: UUID,
        item_id: UUID,
    ) -> None:
        orcamento = self.obter(empresa_id, orcamento_id)
        validar_editavel(orcamento.status_orcamento)

        item = self._encontrar_item(orcamento, item_id)
        if len(orcamento.itens) <= 1:
            raise OperacaoNaoPermitidaError(
                "O orçamento deve possuir ao menos um item."
            )

        nome_item = item.nome
        orcamento.itens.remove(item)
        self._recalcular_total(orcamento)
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.EDITADO, f"Item '{nome_item}' removido."
        )
        self.session.commit()

    def aceitar_renegociacao(self, empresa_id: UUID, orcamento_id: UUID) -> Orcamento:
        orcamento = self.obter(empresa_id, orcamento_id)
        if orcamento.status_orcamento != StatusOrcamento.EM_RENEGOCIACAO:
            raise TransicaoInvalidaError(
                "Só é possível aceitar renegociação quando o orçamento está em renegociação."
            )

        validar_transicao(orcamento.status_orcamento, StatusOrcamento.APROVADO)
        orcamento.status_orcamento = StatusOrcamento.APROVADO
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.APROVADO, "Empresa aceitou a renegociação."
        )
        self.session.commit()
        return orcamento

    def finalizar(self, empresa_id: UUID, orcamento_id: UUID) -> Orcamento:
        orcamento = self.obter(empresa_id, orcamento_id)
        validar_transicao(orcamento.status_orcamento, StatusOrcamento.FINALIZADO)
        orcamento.status_orcamento = StatusOrcamento.FINALIZADO
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.FINALIZADO, "Orçamento finalizado pela empresa."
        )
        self.session.commit()
        return orcamento

    def cancelar(self, empresa_id: UUID, orcamento_id: UUID) -> Orcamento:
        orcamento = self.obter(empresa_id, orcamento_id)
        validar_transicao(orcamento.status_orcamento, StatusOrcamento.CANCELADO)
        orcamento.status_orcamento = StatusOrcamento.CANCELADO
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.CANCELADO, "Orçamento cancelado pela empresa."
        )
        self.session.commit()
        return orcamento

    def listar_historico(
        self, empresa_id: UUID, orcamento_id: UUID
    ) -> list[HistoricoOrcamento]:
        self.obter(empresa_id, orcamento_id)
        return self.repo.list_historico(orcamento_id)

    # ---------- Renegociações (área autenticada da empresa) ----------
    def criar_contraproposta_empresa(
        self,
        empresa_id: UUID,
        orcamento_id: UUID,
        dados: RenegociacaoCreate,
    ) -> Renegociacao:
        orcamento = self.obter(empresa_id, orcamento_id)
        if orcamento.status_orcamento != StatusOrcamento.EM_RENEGOCIACAO:
            raise TransicaoInvalidaError(
                "Só é possível enviar contraproposta quando o orçamento está em renegociação."
            )

        validar_transicao(orcamento.status_orcamento, StatusOrcamento.EM_RENEGOCIACAO)
        renegociacao = Renegociacao(
            orcamento_id=orcamento.id,
            autor=AutorRenegociacao.EMPRESA,
            **dados.model_dump(),
        )
        self.repo.add_renegociacao(renegociacao)
        self._registrar_historico(
            orcamento, TipoEvento.CONTRAPROPOSTA, "Empresa enviou contraproposta."
        )
        self.session.commit()
        return renegociacao

    def listar_renegociacoes(
        self, empresa_id: UUID, orcamento_id: UUID
    ) -> list[Renegociacao]:
        self.obter(empresa_id, orcamento_id)
        return self.repo.list_renegociacoes(orcamento_id)

    # ---------- Área pública do cliente (por token_acesso) ----------
    def obter_por_token(self, token: str) -> Orcamento:
        orcamento = self.repo.get_by_token(token)
        if orcamento is None:
            raise NaoEncontradoError("Orçamento não encontrado.")
        return orcamento

    def aprovar_por_token(self, token: str) -> Orcamento:
        orcamento = self.obter_por_token(token)
        validar_transicao(orcamento.status_orcamento, StatusOrcamento.APROVADO)
        orcamento.status_orcamento = StatusOrcamento.APROVADO
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.APROVADO, "Orçamento aprovado pelo cliente."
        )
        self.session.commit()
        return orcamento

    def recusar_por_token(self, token: str) -> Orcamento:
        orcamento = self.obter_por_token(token)
        validar_transicao(orcamento.status_orcamento, StatusOrcamento.CANCELADO)
        orcamento.status_orcamento = StatusOrcamento.CANCELADO
        self.session.flush()
        self._registrar_historico(
            orcamento, TipoEvento.CANCELADO, "Orçamento recusado pelo cliente."
        )
        self.session.commit()
        return orcamento

    def solicitar_renegociacao_por_token(
        self, token: str, dados: RenegociacaoCreate
    ) -> Renegociacao:
        orcamento = self.obter_por_token(token)
        if not orcamento.permite_renegociacao:
            raise OperacaoNaoPermitidaError(
                "Este orçamento não permite renegociação."
            )

        validar_transicao(orcamento.status_orcamento, StatusOrcamento.EM_RENEGOCIACAO)
        orcamento.status_orcamento = StatusOrcamento.EM_RENEGOCIACAO
        renegociacao = Renegociacao(
            orcamento_id=orcamento.id,
            autor=AutorRenegociacao.CLIENTE,
            **dados.model_dump(),
        )
        self.repo.add_renegociacao(renegociacao)
        self.session.flush()
        self._registrar_historico(
            orcamento,
            TipoEvento.RENEGOCIACAO_SOLICITADA,
            "Cliente solicitou renegociação.",
        )
        self.session.commit()
        return renegociacao
