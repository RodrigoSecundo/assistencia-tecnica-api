from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import ServiceOrderPriority, ServiceOrderStatus


def agora_utc() -> datetime:
    return datetime.now(timezone.utc)


class ServiceOrder(Base):
    __tablename__ = "service_orders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    number: Mapped[str] = mapped_column(String(30), nullable=False, unique=True, index=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False)
    technician_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    equipment: Mapped[str] = mapped_column(String(120), nullable=False)
    problem_description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ServiceOrderStatus] = mapped_column(
        Enum(ServiceOrderStatus),
        default=ServiceOrderStatus.OPEN,
        nullable=False,
        index=True,
    )
    priority: Mapped[ServiceOrderPriority] = mapped_column(
        Enum(ServiceOrderPriority),
        default=ServiceOrderPriority.MEDIUM,
        nullable=False,
        index=True,
    )
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc, onupdate=agora_utc, nullable=False)

    client: Mapped["Client"] = relationship(back_populates="service_orders")
    technician: Mapped["User | None"] = relationship(back_populates="assigned_orders", foreign_keys=[technician_id])
    history_entries: Mapped[list["ServiceOrderHistory"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
        order_by="ServiceOrderHistory.created_at",
    )
    used_parts: Mapped[list["OrderPart"]] = relationship(
        back_populates="service_order",
        cascade="all, delete-orphan",
    )

    @property
    def tempo_atendimento_minutos(self) -> int | None:
        if not self.completed_at:
            return None
        return int((self.completed_at - self.opened_at).total_seconds() // 60)


class ServiceOrderHistory(Base):
    __tablename__ = "service_order_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    service_order_id: Mapped[int] = mapped_column(ForeignKey("service_orders.id", ondelete="CASCADE"), nullable=False)
    changed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    from_status: Mapped[ServiceOrderStatus | None] = mapped_column(Enum(ServiceOrderStatus), nullable=True)
    to_status: Mapped[ServiceOrderStatus] = mapped_column(Enum(ServiceOrderStatus), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc, nullable=False)

    service_order: Mapped[ServiceOrder] = relationship(back_populates="history_entries")
    changed_by: Mapped["User | None"] = relationship(back_populates="status_changes", foreign_keys=[changed_by_user_id])


class OrderPart(Base):
    __tablename__ = "order_parts"
    __table_args__ = (UniqueConstraint("service_order_id", "part_id", name="uq_order_parts_order_part"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    service_order_id: Mapped[int] = mapped_column(ForeignKey("service_orders.id", ondelete="CASCADE"), nullable=False)
    part_id: Mapped[int] = mapped_column(ForeignKey("parts.id", ondelete="RESTRICT"), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc, nullable=False)

    service_order: Mapped[ServiceOrder] = relationship(back_populates="used_parts")
    part: Mapped["Part"] = relationship(back_populates="order_links")
