from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import exigir_perfis
from app.db.session import obter_db
from app.models.enums import UserRole
from app.schemas.part import PartCreate, PartRead, PartStockMovementRead, PartUpdate, StockMovementCreate
from app.services.part_service import PartService

router = APIRouter(prefix="/parts", tags=["Peças"])


@router.post("", response_model=PartRead)
def criar_peca(
    payload: PartCreate,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> PartRead:
    return PartService(db).criar(payload, ator_id=current_user.id)


@router.get("", response_model=list[PartRead])
def listar_pecas(
    search: str | None = Query(default=None),
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> list[PartRead]:
    return PartService(db).listar(search=search)


@router.get("/{part_id}", response_model=PartRead)
def obter_peca(
    part_id: int,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> PartRead:
    return PartService(db).obter(part_id)


@router.patch("/{part_id}", response_model=PartRead)
def atualizar_peca(
    part_id: int,
    payload: PartUpdate,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> PartRead:
    return PartService(db).atualizar(part_id, payload)


@router.post("/{part_id}/stock", response_model=PartStockMovementRead)
def movimentar_estoque(
    part_id: int,
    payload: StockMovementCreate,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> PartStockMovementRead:
    return PartService(db).movimentar_estoque(part_id, payload, ator_id=current_user.id)


@router.get("/{part_id}/movements", response_model=list[PartStockMovementRead])
def listar_movimentacoes_estoque(
    part_id: int,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> list[PartStockMovementRead]:
    return PartService(db).listar_movimentacoes(part_id)
