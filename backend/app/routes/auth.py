from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.schemas import TokenResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    """Autentica a empresa (username=email, password=senha) e retorna o JWT."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")
