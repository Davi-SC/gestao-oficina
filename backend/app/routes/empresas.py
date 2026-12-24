from fastapi import APIRouter, Depends

from app.core.dependencies import (
    CurrentEmpresa,
    EmpresaServiceDep,
    get_current_user,
)
from app.schemas import EmpresaRead, EmpresaUpdate

router = APIRouter(
    prefix="/empresas",
    tags=["Empresas"],
    dependencies=[Depends(get_current_user)],
)


@router.get("/me", response_model=EmpresaRead)
def read_empresa_me(empresa: CurrentEmpresa):
    """Retorna os dados da empresa autenticada."""
    return empresa


@router.patch("/me", response_model=EmpresaRead)
def update_empresa_me(
    dados: EmpresaUpdate,
    empresa: CurrentEmpresa,
    service: EmpresaServiceDep,
):
    """Atualiza parcialmente os dados da empresa autenticada."""
    return service.atualizar(empresa, dados)
