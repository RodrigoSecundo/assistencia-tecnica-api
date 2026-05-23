from datetime import datetime, timezone

from app.core.exceptions import UnauthorizedException
from app.core.security import criar_token_acesso, verificar_senha
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthenticatedUser, LoginRequest, TokenResponse


class AuthService:
    def __init__(self, db) -> None:
        self.db = db
        self.user_repository = UserRepository(db)

    def autenticar(self, payload: LoginRequest) -> TokenResponse:
        user = self.user_repository.buscar_por_email(payload.email)
        if not user or not verificar_senha(payload.password, user.password_hash):
            raise UnauthorizedException("Credenciais inválidas")
        if not user.is_active:
            raise UnauthorizedException("Usuário inativo")

        token, _, expires_at = criar_token_acesso(str(user.id), user.role.value)
        return TokenResponse(access_token=token, expires_at=expires_at)

    def encerrar_sessao(self, *, token_payload: dict, user_id: int | None) -> None:
        jti = token_payload.get("jti")
        if not jti:
            raise UnauthorizedException("Token inválido")
        if self.user_repository.esta_com_token_revogado(jti):
            return

        expires_at = datetime.fromtimestamp(token_payload["exp"], tz=timezone.utc)
        self.user_repository.revogar_token(jti=jti, expires_at=expires_at, user_id=user_id)
        self.db.commit()

    @staticmethod
    def serializar_usuario_atual(user) -> AuthenticatedUser:
        return AuthenticatedUser.model_validate(user)
