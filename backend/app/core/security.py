from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.core.config import settings
from app.exceptions import CredenciaisInvalidasError

ALGORITHM = "HS256"
_password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Gera hash Argon2 da senha em texto plano."""
    return _password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compara senha em texto plano com o hash Argon2 armazenado."""
    return _password_hash.verify(plain_password, hashed_password)


def create_access_token(
    subject: str | UUID,
    *,
    expires_delta: timedelta | None = None,
) -> str:
    """Cria um JWT assinado com expiração em UTC."""
    now = datetime.now(UTC)
    expire = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {
        "sub": str(subject),
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> UUID:
    """Valida assinatura/expiração do JWT e retorna o UUID do subject (empresa_id)."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
        subject = payload.get("sub")
        if not isinstance(subject, str):
            raise CredenciaisInvalidasError("Token inválido.")
        return UUID(subject)
    except (InvalidTokenError, ValueError) as exc:
        raise CredenciaisInvalidasError("Token inválido ou expirado.") from exc
