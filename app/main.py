from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app.middlewares.exception_handlers import registrar_tratadores_excecao

app = FastAPI(title=settings.app_name, version="1.0.0")
registrar_tratadores_excecao(app)
app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/health")
def verificar_saude() -> dict[str, str]:
    return {"status": "ok"}
