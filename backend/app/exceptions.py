from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Exceção base para erros de domínio da aplicação."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    code: str = "app_error"
    default_message: str = "Erro ao processar a solicitação."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)


class NaoEncontradoError(AppError):
    """Recurso inexistente ou pertencente a outra empresa (evita vazar existência)."""

    status_code = status.HTTP_404_NOT_FOUND
    code = "not_found"
    default_message = "Recurso não encontrado."


class ConflitoError(AppError):
    """Violação de unicidade ou integridade (ex.: e-mail/CNPJ duplicado, FK em uso)."""

    status_code = status.HTTP_409_CONFLICT
    code = "conflict"
    default_message = "Conflito com o estado atual do recurso."


class CredenciaisInvalidasError(AppError):
    """Falha de autenticação (e-mail/senha inválidos, token inválido ou empresa inativa)."""

    status_code = status.HTTP_401_UNAUTHORIZED
    code = "invalid_credentials"
    default_message = "Credenciais inválidas."


class TransicaoInvalidaError(AppError):
    """Mudança de status não permitida pela máquina de estados do orçamento."""

    status_code = status.HTTP_409_CONFLICT
    code = "invalid_transition"
    default_message = "Transição de status não permitida."


class OperacaoNaoPermitidaError(AppError):
    """Operação bloqueada por regra de negócio (ex.: renegociação desabilitada)."""

    status_code = status.HTTP_403_FORBIDDEN
    code = "operation_not_allowed"
    default_message = "Operação não permitida."


def register_exception_handlers(app: FastAPI) -> None:
    """Registra os handlers globais que convertem exceções de domínio em respostas HTTP."""

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        headers = (
            {"WWW-Authenticate": "Bearer"}
            if exc.status_code == status.HTTP_401_UNAUTHORIZED
            else None
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "code": exc.code},
            headers=headers,
        )
