from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.client import Client


class ClientRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def buscar_por_id(self, client_id: int) -> Client | None:
        return self.db.get(Client, client_id)

    def buscar_por_cpf(self, cpf: str) -> Client | None:
        statement = select(Client).where(Client.cpf == cpf)
        return self.db.scalar(statement)

    def buscar_por_email(self, email: str) -> Client | None:
        statement = select(Client).where(Client.email == email)
        return self.db.scalar(statement)

    def listar(self, search: str | None = None) -> list[Client]:
        statement = select(Client).order_by(Client.name)
        if search:
            pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    Client.name.ilike(pattern),
                    Client.cpf.like(f"%{search}%"),
                    Client.email.ilike(pattern),
                    Client.phone.like(f"%{search}%"),
                )
            )
        return list(self.db.scalars(statement).all())

    def criar(self, **kwargs) -> Client:
        client = Client(**kwargs)
        self.db.add(client)
        return client
