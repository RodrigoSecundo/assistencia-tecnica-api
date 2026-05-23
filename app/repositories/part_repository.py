from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.part import Part, PartStockMovement


class PartRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def buscar_por_id(self, part_id: int) -> Part | None:
        return self.db.get(Part, part_id)

    def buscar_por_sku(self, sku: str) -> Part | None:
        statement = select(Part).where(Part.sku == sku)
        return self.db.scalar(statement)

    def listar(self, search: str | None = None) -> list[Part]:
        statement = select(Part).order_by(Part.name)
        if search:
            pattern = f"%{search}%"
            statement = statement.where(or_(Part.name.ilike(pattern), Part.sku.ilike(pattern)))
        return list(self.db.scalars(statement).all())

    def criar(self, **kwargs) -> Part:
        part = Part(**kwargs)
        self.db.add(part)
        return part

    def adicionar_movimentacao(self, **kwargs) -> PartStockMovement:
        movement = PartStockMovement(**kwargs)
        self.db.add(movement)
        return movement

    def listar_movimentacoes(self, part_id: int) -> list[PartStockMovement]:
        statement = select(PartStockMovement).where(PartStockMovement.part_id == part_id).order_by(PartStockMovement.created_at.desc())
        return list(self.db.scalars(statement).all())
