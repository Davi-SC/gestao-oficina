from datetime import timedelta
from uuid import uuid4

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    ALGORITHM,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.exceptions import CredenciaisInvalidasError

pytestmark = pytest.mark.unit


def test_hash_e_verify_password() -> None:
    hashed = hash_password("minha_senha_123")

    assert hashed != "minha_senha_123"
    assert hashed.startswith("$argon2")
    assert verify_password("minha_senha_123", hashed) is True
    assert verify_password("senha_errada", hashed) is False


def test_create_e_decode_access_token() -> None:
    empresa_id = uuid4()
    token = create_access_token(empresa_id)

    assert decode_access_token(token) == empresa_id


def test_decode_token_expirado_lanca_erro() -> None:
    token = create_access_token(uuid4(), expires_delta=timedelta(seconds=-1))

    with pytest.raises(CredenciaisInvalidasError):
        decode_access_token(token)


def test_decode_token_invalido_lanca_erro() -> None:
    with pytest.raises(CredenciaisInvalidasError):
        decode_access_token("token.totalmente.invalido")


def test_decode_token_com_sub_nao_uuid_lanca_erro() -> None:
    token = jwt.encode({"sub": "nao-e-um-uuid"}, settings.SECRET_KEY, algorithm=ALGORITHM)

    with pytest.raises(CredenciaisInvalidasError):
        decode_access_token(token)


def test_decode_token_sem_sub_lanca_erro() -> None:
    token = jwt.encode({"foo": "bar"}, settings.SECRET_KEY, algorithm=ALGORITHM)

    with pytest.raises(CredenciaisInvalidasError):
        decode_access_token(token)
