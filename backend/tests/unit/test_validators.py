import pytest

from app.validators import validar_cnpj

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("11.222.333/0001-81", "11222333000181"),
        ("11222333000181", "11222333000181"),
        (" 11.222.333/0001-81 ", "11222333000181"),
        ("12.ABC.345/01DE-35", "12ABC34501DE35"),
        ("12.abc.345/01de-35", "12ABC34501DE35"),
        ("12ABC34501DE35", "12ABC34501DE35"),
    ],
)
def test_validar_cnpj_valido(entrada: str, esperado: str) -> None:
    assert validar_cnpj(entrada) == esperado


@pytest.mark.parametrize(
    "cnpj_invalido",
    [
        "",
        "123",
        "1122233300018",  # 13 caracteres
        "112223330001810",  # 15 caracteres
        "00000000000000",  # sequência repetida
        "11111111111111",  # sequência repetida
        "11.222.333/0001-82",  # dígito verificador incorreto
        "12.ABC.345/01DE-36",  # dígito verificador alfanumérico incorreto
        "12.ABC.345/01DE-3A",  # letra na posição de dígito verificador
        "11.222.333/0001-8!",  # caractere especial inválido
    ],
)
def test_validar_cnpj_invalido(cnpj_invalido: str) -> None:
    with pytest.raises(ValueError, match="CNPJ inválido"):
        validar_cnpj(cnpj_invalido)
