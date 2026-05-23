from app.core.exceptions import BadRequestException, NotFoundException
from app.core.security import gerar_hash_senha
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserRead


class UserService:
    def __init__(self, db) -> None:
        self.db = db
        self.user_repository = UserRepository(db)

    def criar(self, payload: UserCreate) -> UserRead:
        if self.user_repository.buscar_por_email(payload.email):
            raise BadRequestException("Já existe usuário com este e-mail")

        user = self.user_repository.criar(
            name=payload.name,
            email=payload.email,
            password_hash=gerar_hash_senha(payload.password),
            role=payload.role,
            is_active=payload.is_active,
        )
        self.db.commit()
        self.db.refresh(user)
        return UserRead.model_validate(user)

    def listar(self, search: str | None = None):
        return [UserRead.model_validate(user) for user in self.user_repository.listar(search=search)]

    def obter(self, user_id: int) -> UserRead:
        user = self.user_repository.buscar_por_id(user_id)
        if not user:
            raise NotFoundException("Usuário não encontrado")
        return UserRead.model_validate(user)
