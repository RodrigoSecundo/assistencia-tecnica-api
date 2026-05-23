from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.enums import ServiceOrderStatus


class OrdersByStatusItem(BaseModel):
    status: ServiceOrderStatus
    total: int


class OverdueOrderItem(BaseModel):
    id: int
    number: str
    status: ServiceOrderStatus
    due_at: datetime
    client_name: str
    technician_name: str | None


class TopTechnicianItem(BaseModel):
    technician_id: int
    technician_name: str
    completed_orders: int


class MostUsedPartItem(BaseModel):
    part_id: int
    part_name: str
    sku: str
    total_quantity: int


class AverageServiceTimeItem(BaseModel):
    average_minutes: Decimal | None
