from fastapi import FastAPI

app = FastAPI(
    title="Gestão de Oficina",
    description="API para gestão de orçamentos e negociações.",
    version="0.0.1",
)

@app.get("/")
def read_root():
    return {"Hello": "World"}