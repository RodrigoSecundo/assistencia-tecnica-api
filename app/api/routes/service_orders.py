from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import exigir_perfis
from app.db.session import obter_db
from app.models.enums import ServiceOrderStatus, UserRole
from app.schemas.service_order import (
    AddPartRequest,
    AssignTechnicianRequest,
    CancelOrderRequest,
    CloseOrderRequest,
    ServiceOrderCreate,
    ServiceOrderHistoryRead,
    ServiceOrderRead,
    ServiceOrderUpdate,
    StatusUpdateRequest,
)
from app.services.service_order_service import ServiceOrderService

router = APIRouter(prefix="/service-orders", tags=["Ordens de Serviço"])


@router.post("", response_model=ServiceOrderRead)
def criar_ordem(
    payload: ServiceOrderCreate,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).criar(payload, ator_id=current_user.id)


@router.get("", response_model=list[ServiceOrderRead])
def listar_ordens(
    search: str | None = Query(default=None),
    status: ServiceOrderStatus | None = Query(default=None),
    technician_id: int | None = Query(default=None),
    client_id: int | None = Query(default=None),
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> list[ServiceOrderRead]:
    return ServiceOrderService(db).listar(
        search=search,
        status=status,
        technician_id=technician_id,
        client_id=client_id,
    )


@router.get("/{order_id}", response_model=ServiceOrderRead)
def obter_ordem(
    order_id: int,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).obter(order_id)


@router.patch("/{order_id}", response_model=ServiceOrderRead)
def atualizar_ordem(
    order_id: int,
    payload: ServiceOrderUpdate,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).atualizar(order_id, payload)


@router.patch("/{order_id}/assign-technician", response_model=ServiceOrderRead)
def atribuir_tecnico(
    order_id: int,
    payload: AssignTechnicianRequest,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).atribuir_tecnico(order_id, payload)


@router.patch("/{order_id}/status", response_model=ServiceOrderRead)
def atualizar_status_ordem(
    order_id: int,
    payload: StatusUpdateRequest,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).atualizar_status(order_id, payload, ator_id=current_user.id)


@router.post("/{order_id}/close", response_model=ServiceOrderRead)
def concluir_ordem(
    order_id: int,
    payload: CloseOrderRequest,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).concluir(order_id, payload, ator_id=current_user.id)


@router.post("/{order_id}/cancel", response_model=ServiceOrderRead)
def cancelar_ordem(
    order_id: int,
    payload: CancelOrderRequest,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).cancelar(order_id, payload, ator_id=current_user.id)


@router.post("/{order_id}/parts", response_model=ServiceOrderRead)
def adicionar_peca_na_ordem(
    order_id: int,
    payload: AddPartRequest,
    db: Session = Depends(obter_db),
    current_user=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> ServiceOrderRead:
    return ServiceOrderService(db).adicionar_peca(order_id, payload, ator_id=current_user.id)


@router.get("/{order_id}/history", response_model=list[ServiceOrderHistoryRead])
def listar_historico_ordem(
    order_id: int,
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT, UserRole.TECHNICIAN)),
) -> list[ServiceOrderHistoryRead]:
    return ServiceOrderService(db).listar_historico(order_id)
