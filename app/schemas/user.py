from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.enums import UserRole
from app.schemas.common import BaseSchema


class UserBase(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    email: EmailStr
    role: UserRole
    is_active: bool = True


class UserCreate(UserBase):
    password: str = Field(min_length=6, max_length=64)


class UserRead(BaseSchema):
    id: int
    name: str
    email: EmailStr
    role: UserRole
    is_active: bool
    created_at: datetime


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=120)
    password: str | None = Field(default=None, min_length=6, max_length=64)
    role: UserRole | None = None
    is_active: bool | None = None


class UserSummary(BaseSchema):
    id: int
    name: str
    email: EmailStr
    role: UserRole


class UserQuery(BaseModel):
    search: str | None = None

    @field_validator("search")
    @classmethod
    def normalizar_busca(cls, value: str | None) -> str | None:
        return value.strip() if value else value
