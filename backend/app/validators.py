import re
from typing import Annotated

from pydantic import AfterValidator

_PESOS_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
_PESOS_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]


def _digito(base: str, pesos: list[int]) -> str:
    # CNPJ alfanumérico: valor do caractere = ord(c) - 48 ('0'-'9' -> 0-9, 'A'-'Z' -> 17-42)
    soma = sum((ord(c) - 48) * p for c, p in zip(base, pesos, strict=True))
    resto = soma % 11
    return "0" if resto < 2 else str(11 - resto)


def validar_cnpj(v: str) -> str:
    """Valida CNPJ numérico ou alfanumérico e retorna normalizado (sem máscara, maiúsculo)."""
    cnpj = re.sub(r"[./\-\s]", "", v).upper()

    if not re.fullmatch(r"[0-9A-Z]{12}[0-9]{2}", cnpj):
        raise ValueError("CNPJ inválido")
    if cnpj == cnpj[0] * 14:
        raise ValueError("CNPJ inválido")

    d1 = _digito(cnpj[:12], _PESOS_1)
    d2 = _digito(cnpj[:12] + d1, _PESOS_2)
    if cnpj[12:] != d1 + d2:
        raise ValueError("CNPJ inválido")
    return cnpj


CNPJ = Annotated[str, AfterValidator(validar_cnpj)]
