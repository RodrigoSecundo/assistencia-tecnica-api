from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class StockSummary(BaseModel):
    previous_stock: int
    new_stock: int


class AddressData(BaseModel):
    cep: str
    street: str
    neighborhood: str
    city: str
    state: str


class DecimalValue(BaseModel):
    value: Decimal


class TimestampedSchema(BaseSchema):
    created_at: datetime
    updated_at: datetime
