from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.dependencies import AuthServiceDep
from app.schemas import EmpresaCreate, EmpresaRead, TokenResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/register", response_model=EmpresaRead, status_code=status.HTTP_201_CREATED)
def register(dados: EmpresaCreate, service: AuthServiceDep):
    """Cadastra uma nova empresa com senha armazenada em hash Argon2."""
    return service.registrar(dados)


@router.post("/login", response_model=TokenResponse)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthServiceDep,
):
    """Autentica a empresa (username=email, password=senha) e retorna o JWT."""
    return service.autenticar(form_data.username, form_data.password)
