from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import exigir_perfis
from app.db.session import obter_db
from app.models.enums import UserRole
from app.schemas.user import UserCreate, UserRead
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Usuários"])


@router.post("", response_model=UserRead)
def criar_usuario(
    payload: UserCreate,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN)),
) -> UserRead:
    return UserService(db).criar(payload)


@router.get("", response_model=list[UserRead])
def listar_usuarios(
    search: str | None = Query(default=None),
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN)),
) -> list[UserRead]:
    return UserService(db).listar(search=search)


@router.get("/{user_id}", response_model=UserRead)
def obter_usuario(
    user_id: int,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN)),
) -> UserRead:
    return UserService(db).obter(user_id)
