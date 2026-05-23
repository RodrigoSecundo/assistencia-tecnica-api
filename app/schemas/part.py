from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.enums import StockMovementType
from app.schemas.common import BaseSchema


class PartBase(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    sku: str = Field(min_length=3, max_length=60)
    description: str | None = Field(default=None, max_length=500)
    minimum_stock: int = Field(default=0, ge=0)
    unit_price: Decimal = Field(gt=0)


class PartCreate(PartBase):
    initial_stock: int = Field(default=0, ge=0)


class PartUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    minimum_stock: int | None = Field(default=None, ge=0)
    unit_price: Decimal | None = Field(default=None, gt=0)


class PartRead(BaseSchema):
    id: int
    name: str
    sku: str
    description: str | None
    stock_quantity: int
    minimum_stock: int
    unit_price: Decimal
    created_at: datetime
    updated_at: datetime


class StockMovementCreate(BaseModel):
    movement_type: StockMovementType
    quantity: int
    reason: str = Field(min_length=3, max_length=255)

    @field_validator("quantity")
    @classmethod
    def validar_quantidade(cls, value: int) -> int:
        if value == 0:
            raise ValueError("Quantidade deve ser diferente de zero")
        return value


class PartStockMovementRead(BaseSchema):
    id: int
    movement_type: StockMovementType
    quantity: int
    previous_stock: int
    new_stock: int
    reason: str
    service_order_id: int | None
    user_id: int | None
    created_at: datetime


class OrderPartRead(BaseModel):
    id: int
    part_id: int
    part_name: str
    sku: str
    quantity: int
    unit_price: Decimal
    created_at: datetime
