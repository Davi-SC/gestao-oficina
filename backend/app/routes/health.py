from fastapi import APIRouter

router = APIRouter(tags=["Infraestrutura"])


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
