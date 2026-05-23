from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.enums import UserRole
from app.models.user import RevokedToken, User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def buscar_por_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def buscar_por_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.db.scalar(statement)

    def listar(self, search: str | None = None, role: UserRole | None = None) -> list[User]:
        statement = select(User).order_by(User.name)
        if search:
            pattern = f"%{search}%"
            statement = statement.where(or_(User.name.ilike(pattern), User.email.ilike(pattern)))
        if role:
            statement = statement.where(User.role == role)
        return list(self.db.scalars(statement).all())

    def criar(self, **kwargs) -> User:
        user = User(**kwargs)
        self.db.add(user)
        return user

    def buscar_tecnico_ativo(self, user_id: int) -> User | None:
        statement = select(User).where(
            User.id == user_id,
            User.role == UserRole.TECHNICIAN,
            User.is_active.is_(True),
        )
        return self.db.scalar(statement)

    def esta_com_token_revogado(self, jti: str) -> bool:
        statement = select(RevokedToken).where(RevokedToken.jti == jti)
        return self.db.scalar(statement) is not None

    def revogar_token(self, *, jti: str, expires_at, user_id: int | None) -> RevokedToken:
        token = RevokedToken(jti=jti, expires_at=expires_at, user_id=user_id)
        self.db.add(token)
        return token
