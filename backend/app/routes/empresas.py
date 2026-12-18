from fastapi import APIRouter, HTTPException, status

from app.schemas import EmpresaCreate, EmpresaRead, EmpresaUpdate

router = APIRouter(prefix="/empresas", tags=["Empresas"])


@router.post("", response_model=EmpresaRead, status_code=status.HTTP_201_CREATED)
def create_empresa(dados: EmpresaCreate):
    """Cadastro de nova empresa (rota pública)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")

@router.get("/me", response_model=EmpresaRead)
def read_empresa_me():
    """Retorna os dados da empresa autenticada."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")

@router.patch("/me", response_model=EmpresaRead)
def update_empresa_me(dados: EmpresaUpdate):
    """Atualiza parcialmente os dados da empresa autenticada."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")
