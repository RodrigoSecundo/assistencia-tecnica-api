from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.core.security import decodificar_token
from app.db.session import obter_db
from app.repositories.user_repository import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def obter_autenticacao_atual(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db=Depends(obter_db),
) -> dict:
    if credentials is None:
        raise UnauthorizedException("Credenciais ausentes")

    token = credentials.credentials
    payload = decodificar_token(token)
    jti = payload.get("jti")
    if not jti:
        raise UnauthorizedException("Token inválido")

    repositorio = UserRepository(db)
    if repositorio.esta_com_token_revogado(jti):
        raise UnauthorizedException("Token revogado")

    subject = payload.get("sub")
    if not subject:
        raise UnauthorizedException("Token inválido")

    user = repositorio.buscar_por_id(int(subject))
    if not user or not user.is_active:
        raise UnauthorizedException("Usuário não encontrado ou inativo")

    return {"user": user, "payload": payload, "token": token}


def obter_usuario_atual(auth: dict = Depends(obter_autenticacao_atual)):
    return auth["user"]


def exigir_perfis(*roles) -> Callable:
    def validar_perfis(auth: dict = Depends(obter_autenticacao_atual)):
        user = auth["user"]
        if user.role not in roles:
            raise ForbiddenException()
        return user

    return validar_perfis
