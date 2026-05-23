from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import exigir_perfis
from app.db.session import obter_db
from app.models.enums import UserRole
from app.schemas.report import AverageServiceTimeItem, MostUsedPartItem, OrdersByStatusItem, OverdueOrderItem, TopTechnicianItem
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Relatórios"])


@router.get("/orders-by-status", response_model=list[OrdersByStatusItem])
def ordens_por_status(
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> list[OrdersByStatusItem]:
    return ReportService(db).listar_ordens_por_status()


@router.get("/overdue-orders", response_model=list[OverdueOrderItem])
def listar_ordens_em_atraso(
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> list[OverdueOrderItem]:
    return ReportService(db).listar_ordens_em_atraso()


@router.get("/top-technicians", response_model=list[TopTechnicianItem])
def listar_tecnicos_destaque(
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> list[TopTechnicianItem]:
    return ReportService(db).listar_tecnicos_destaque(limit=limit)


@router.get("/most-used-parts", response_model=list[MostUsedPartItem])
def listar_pecas_mais_utilizadas(
    limit: int = Query(default=5, ge=1, le=20),
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> list[MostUsedPartItem]:
    return ReportService(db).listar_pecas_mais_utilizadas(limit=limit)


@router.get("/average-service-time", response_model=AverageServiceTimeItem)
def obter_tempo_medio_atendimento(
    db: Session = Depends(obter_db),
    _=Depends(exigir_perfis(UserRole.ADMIN, UserRole.ATTENDANT)),
) -> AverageServiceTimeItem:
    return ReportService(db).obter_tempo_medio_atendimento()
