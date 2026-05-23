from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import exigir_perfis
from app.db.session import obter_db
from app.models.enums import UserRole
from app.schemas.client import ClientCreate, ClientRead, ClientUpdate
from app.services.client_service import ClientService

router = APIRouter(prefix="/clients", tags=["Clientes"])


@router.post("", response_model=ClientRead)
def criar_cliente(
    payload: ClientCreate,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> ClientRead:
    return ClientService(db).criar(payload)


@router.get("", response_model=list[ClientRead])
def listar_clientes(
    search: str | None = Query(default=None),
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> list[ClientRead]:
    return ClientService(db).listar(search=search)


@router.get("/{client_id}", response_model=ClientRead)
def obter_cliente(
    client_id: int,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> ClientRead:
    return ClientService(db).obter(client_id)


@router.patch("/{client_id}", response_model=ClientRead)
def atualizar_cliente(
    client_id: int,
    payload: ClientUpdate,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> ClientRead:
    return ClientService(db).atualizar(client_id, payload)
