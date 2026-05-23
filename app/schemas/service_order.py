from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.enums import ServiceOrderPriority, ServiceOrderStatus
from app.schemas.client import ClientRead
from app.schemas.part import OrderPartRead
from app.schemas.user import UserSummary


class ServiceOrderCreate(BaseModel):
    client_id: int = Field(gt=0)
    equipment: str = Field(min_length=2, max_length=120)
    problem_description: str = Field(min_length=5, max_length=2000)
    priority: ServiceOrderPriority = ServiceOrderPriority.MEDIUM
    due_at: datetime
    technician_id: int | None = Field(default=None, gt=0)


class ServiceOrderUpdate(BaseModel):
    equipment: str | None = Field(default=None, min_length=2, max_length=120)
    problem_description: str | None = Field(default=None, min_length=5, max_length=2000)
    priority: ServiceOrderPriority | None = None
    due_at: datetime | None = None


class AssignTechnicianRequest(BaseModel):
    technician_id: int = Field(gt=0)


class StatusUpdateRequest(BaseModel):
    status: ServiceOrderStatus
    notes: str | None = Field(default=None, max_length=500)


class CancelOrderRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class CloseOrderRequest(BaseModel):
    notes: str | None = Field(default=None, max_length=500)


class AddPartRequest(BaseModel):
    part_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class ServiceOrderHistoryRead(BaseModel):
    id: int
    from_status: ServiceOrderStatus | None
    to_status: ServiceOrderStatus
    notes: str | None
    created_at: datetime
    changed_by: UserSummary | None


class ServiceOrderRead(BaseModel):
    id: int
    number: str
    client: ClientRead
    equipment: str
    problem_description: str
    status: ServiceOrderStatus
    priority: ServiceOrderPriority
    technician: UserSummary | None
    due_at: datetime
    opened_at: datetime
    completed_at: datetime | None
    cancelled_reason: str | None
    service_time_minutes: int | None
    history_entries: list[ServiceOrderHistoryRead]
    used_parts: list[OrderPartRead]


class ServiceOrderStatusCount(BaseModel):
    status: ServiceOrderStatus
    total: int


class AverageServiceTimeResponse(BaseModel):
    average_minutes: Decimal | None
