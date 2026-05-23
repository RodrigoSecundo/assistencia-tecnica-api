from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.schemas.common import BaseSchema


def apenas_digitos(value: str) -> str:
    return "".join(char for char in value if char.isdigit())


class ClientBase(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    cpf: str = Field(min_length=11, max_length=14)
    phone: str = Field(min_length=10, max_length=20)
    email: EmailStr
    cep: str = Field(min_length=8, max_length=9)
    number: str = Field(min_length=1, max_length=20)
    complement: str | None = Field(default=None, max_length=120)
    address_reference: str | None = Field(default=None, max_length=255)

    @field_validator("cpf")
    @classmethod
    def normalizar_cpf(cls, value: str) -> str:
        normalizado = apenas_digitos(value)
        if len(normalizado) != 11:
            raise ValueError("CPF deve conter 11 dígitos")
        return normalizado

    @field_validator("phone")
    @classmethod
    def normalizar_telefone(cls, value: str) -> str:
        normalizado = apenas_digitos(value)
        if len(normalizado) < 10:
            raise ValueError("Telefone inválido")
        return normalizado

    @field_validator("cep")
    @classmethod
    def normalizar_cep(cls, value: str) -> str:
        normalizado = apenas_digitos(value)
        if len(normalizado) != 8:
            raise ValueError("CEP deve conter 8 dígitos")
        return normalizado


class ClientCreate(ClientBase):
    pass


class ClientUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=3, max_length=120)
    phone: str | None = Field(default=None, min_length=10, max_length=20)
    email: EmailStr | None = None
    cep: str | None = Field(default=None, min_length=8, max_length=9)
    number: str | None = Field(default=None, min_length=1, max_length=20)
    complement: str | None = Field(default=None, max_length=120)
    address_reference: str | None = Field(default=None, max_length=255)

    @field_validator("phone")
    @classmethod
    def normalizar_telefone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        normalizado = apenas_digitos(value)
        if len(normalizado) < 10:
            raise ValueError("Telefone inválido")
        return normalizado

    @field_validator("cep")
    @classmethod
    def normalizar_cep(cls, value: str | None) -> str | None:
        if value is None:
            return value
        normalizado = apenas_digitos(value)
        if len(normalizado) != 8:
            raise ValueError("CEP deve conter 8 dígitos")
        return normalizado


class ClientRead(BaseSchema):
    id: int
    name: str
    cpf: str
    phone: str
    email: EmailStr
    cep: str
    street: str
    number: str
    neighborhood: str
    city: str
    state: str
    complement: str | None
    address_reference: str | None
    created_at: datetime
    updated_at: datetime
