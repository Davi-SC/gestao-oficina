from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas import ClienteCreate, ClienteRead, ClienteUpdate

router = APIRouter(prefix="/clientes", tags=["Clientes"])

@router.post("", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
def create_cliente(dados: ClienteCreate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")

@router.get("", response_model=list[ClienteRead])
def list_clientes(
    busca: str | None = Query(default=None, min_length=1, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")

@router.get("/{cliente_id}", response_model=ClienteRead)
def read_cliente(cliente_id: UUID):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")

@router.patch("/{cliente_id}", response_model=ClienteRead)
def update_cliente(cliente_id: UUID, dados: ClienteUpdate):
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")

@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cliente(cliente_id: UUID):
    """Remove o cliente (bloqueado pelo banco caso possua orçamentos vinculados)."""
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Não implementado")