from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette import status

from app.core.exceptions import AppException


def registrar_tratadores_excecao(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def tratar_excecao_aplicacao(_: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail, "errors": exc.errors},
        )

    @app.exception_handler(RequestValidationError)
    async def tratar_excecao_validacao(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Erro de validação", "errors": exc.errors()},
        )

    @app.exception_handler(IntegrityError)
    async def tratar_erro_integridade(_: Request, exc: IntegrityError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Conflito de dados", "errors": [{"message": str(exc.orig)}]},
        )
