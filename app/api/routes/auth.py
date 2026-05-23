from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import obter_autenticacao_atual, obter_usuario_atual
from app.db.session import obter_db
from app.schemas.auth import AuthenticatedUser, LoginRequest, TokenResponse
from app.schemas.common import MessageResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def autenticar(payload: LoginRequest, db: Session = Depends(obter_db)) -> TokenResponse:
    return AuthService(db).autenticar(payload)


@router.post("/logout", response_model=MessageResponse)
def encerrar_sessao(auth: dict = Depends(obter_autenticacao_atual), db: Session = Depends(obter_db)) -> MessageResponse:
    AuthService(db).encerrar_sessao(token_payload=auth["payload"], user_id=auth["user"].id)
    return MessageResponse(message="Logout realizado com sucesso")


@router.get("/me", response_model=AuthenticatedUser)
def obter_meus_dados(user=Depends(obter_usuario_atual)) -> AuthenticatedUser:
    return AuthService.serializar_usuario_atual(user)
