from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.enums import ServiceOrderStatus
from app.models.part import Part
from app.models.service_order import OrderPart, ServiceOrder
from app.models.user import User


class ReportRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar_ordens_por_status(self):
        statement = select(ServiceOrder.status, func.count(ServiceOrder.id)).group_by(ServiceOrder.status)
        return self.db.execute(statement).all()

    def listar_tecnicos_destaque(self, limit: int = 5):
        statement = (
            select(User.id, User.name, func.count(ServiceOrder.id).label("completed_orders"))
            .join(ServiceOrder, ServiceOrder.technician_id == User.id)
            .where(ServiceOrder.status == ServiceOrderStatus.COMPLETED)
            .group_by(User.id, User.name)
            .order_by(func.count(ServiceOrder.id).desc(), User.name.asc())
            .limit(limit)
        )
        return self.db.execute(statement).all()

    def listar_pecas_mais_utilizadas(self, limit: int = 5):
        statement = (
            select(Part.id, Part.name, Part.sku, func.sum(OrderPart.quantity).label("total_quantity"))
            .join(OrderPart, OrderPart.part_id == Part.id)
            .group_by(Part.id, Part.name, Part.sku)
            .order_by(func.sum(OrderPart.quantity).desc(), Part.name.asc())
            .limit(limit)
        )
        return self.db.execute(statement).all()

    def obter_tempo_medio_atendimento(self) -> Decimal | None:
        statement = select(
            func.avg((func.julianday(ServiceOrder.completed_at) - func.julianday(ServiceOrder.opened_at)) * 1440)
        ).where(ServiceOrder.status == ServiceOrderStatus.COMPLETED)
        value = self.db.scalar(statement)
        if value is None:
            return None
        return Decimal(str(round(value, 2)))
