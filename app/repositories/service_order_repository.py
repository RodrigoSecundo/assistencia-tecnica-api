from datetime import datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models.enums import ServiceOrderStatus
from app.models.service_order import OrderPart, ServiceOrder, ServiceOrderHistory


ACTIVE_STATUSES = (
    ServiceOrderStatus.OPEN,
    ServiceOrderStatus.IN_PROGRESS,
    ServiceOrderStatus.WAITING_PARTS,
)


class ServiceOrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _consulta_com_relacoes(self):
        return select(ServiceOrder).options(
            joinedload(ServiceOrder.client),
            joinedload(ServiceOrder.technician),
            joinedload(ServiceOrder.history_entries).joinedload(ServiceOrderHistory.changed_by),
            joinedload(ServiceOrder.used_parts).joinedload(OrderPart.part),
        )

    def buscar_por_id(self, order_id: int) -> ServiceOrder | None:
        statement = self._consulta_com_relacoes().where(ServiceOrder.id == order_id)
        return self.db.execute(statement).scalars().unique().one_or_none()

    def listar(
        self,
        *,
        search: str | None = None,
        status: ServiceOrderStatus | None = None,
        technician_id: int | None = None,
        client_id: int | None = None,
    ) -> list[ServiceOrder]:
        statement = self._consulta_com_relacoes().order_by(ServiceOrder.opened_at.desc())
        if search:
            pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    ServiceOrder.number.ilike(pattern),
                    ServiceOrder.equipment.ilike(pattern),
                    ServiceOrder.problem_description.ilike(pattern),
                )
            )
        if status:
            statement = statement.where(ServiceOrder.status == status)
        if technician_id:
            statement = statement.where(ServiceOrder.technician_id == technician_id)
        if client_id:
            statement = statement.where(ServiceOrder.client_id == client_id)
        return list(self.db.execute(statement).scalars().unique().all())

    def criar(self, **kwargs) -> ServiceOrder:
        order = ServiceOrder(**kwargs)
        self.db.add(order)
        return order

    def adicionar_historico(self, **kwargs) -> ServiceOrderHistory:
        history = ServiceOrderHistory(**kwargs)
        self.db.add(history)
        return history

    def buscar_peca_da_ordem(self, service_order_id: int, part_id: int) -> OrderPart | None:
        statement = select(OrderPart).where(
            OrderPart.service_order_id == service_order_id,
            OrderPart.part_id == part_id,
        )
        return self.db.scalar(statement)

    def contar_ordens_ativas_do_tecnico(self, technician_id: int, exclude_order_id: int | None = None) -> int:
        statement = select(func.count(ServiceOrder.id)).where(
            ServiceOrder.technician_id == technician_id,
            ServiceOrder.status.in_(ACTIVE_STATUSES),
        )
        if exclude_order_id:
            statement = statement.where(ServiceOrder.id != exclude_order_id)
        return int(self.db.scalar(statement) or 0)

    def listar_ordens_em_atraso(self) -> list[ServiceOrder]:
        now = datetime.now(timezone.utc)
        statement = self._consulta_com_relacoes().where(
            ServiceOrder.due_at < now,
            ServiceOrder.status.notin_([ServiceOrderStatus.COMPLETED, ServiceOrderStatus.CANCELLED]),
        )
        return list(self.db.execute(statement).scalars().unique().all())
