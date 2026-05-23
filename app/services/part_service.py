from app.core.exceptions import BadRequestException, NotFoundException
from app.models.enums import StockMovementType
from app.repositories.part_repository import PartRepository
from app.schemas.part import PartRead, PartCreate, PartStockMovementRead, PartUpdate, StockMovementCreate


class PartService:
    def __init__(self, db) -> None:
        self.db = db
        self.part_repository = PartRepository(db)

    def criar(self, payload: PartCreate, ator_id: int | None = None) -> PartRead:
        if self.part_repository.buscar_por_sku(payload.sku):
            raise BadRequestException("Já existe peça com este SKU")

        part = self.part_repository.criar(
            name=payload.name,
            sku=payload.sku,
            description=payload.description,
            stock_quantity=payload.initial_stock,
            minimum_stock=payload.minimum_stock,
            unit_price=payload.unit_price,
        )
        self.db.flush()

        if payload.initial_stock > 0:
            self.part_repository.adicionar_movimentacao(
                part_id=part.id,
                service_order_id=None,
                user_id=ator_id,
                movement_type=StockMovementType.INBOUND,
                quantity=payload.initial_stock,
                previous_stock=0,
                new_stock=payload.initial_stock,
                reason="Estoque inicial",
            )

        self.db.commit()
        self.db.refresh(part)
        return PartRead.model_validate(part)

    def listar(self, search: str | None = None) -> list[PartRead]:
        return [PartRead.model_validate(part) for part in self.part_repository.listar(search=search)]

    def obter(self, part_id: int) -> PartRead:
        part = self.part_repository.buscar_por_id(part_id)
        if not part:
            raise NotFoundException("Peça não encontrada")
        return PartRead.model_validate(part)

    def atualizar(self, part_id: int, payload: PartUpdate) -> PartRead:
        part = self.part_repository.buscar_por_id(part_id)
        if not part:
            raise NotFoundException("Peça não encontrada")

        for field in ("name", "description", "minimum_stock", "unit_price"):
            value = getattr(payload, field)
            if value is not None:
                setattr(part, field, value)

        self.db.commit()
        self.db.refresh(part)
        return PartRead.model_validate(part)

    def movimentar_estoque(self, part_id: int, payload: StockMovementCreate, ator_id: int | None) -> PartStockMovementRead:
        part = self.part_repository.buscar_por_id(part_id)
        if not part:
            raise NotFoundException("Peça não encontrada")

        previous_stock = part.stock_quantity
        if payload.movement_type == StockMovementType.INBOUND:
            if payload.quantity < 0:
                raise BadRequestException("Entrada de estoque exige quantidade positiva")
            new_stock = previous_stock + payload.quantity
            stored_quantity = payload.quantity
        elif payload.movement_type == StockMovementType.OUTBOUND:
            if payload.quantity < 0:
                raise BadRequestException("Saída de estoque exige quantidade positiva")
            new_stock = previous_stock - payload.quantity
            stored_quantity = payload.quantity
        else:
            new_stock = previous_stock + payload.quantity
            stored_quantity = payload.quantity

        if new_stock < 0:
            raise BadRequestException("O estoque não pode ficar negativo")

        part.stock_quantity = new_stock
        movement = self.part_repository.adicionar_movimentacao(
            part_id=part.id,
            service_order_id=None,
            user_id=ator_id,
            movement_type=payload.movement_type,
            quantity=stored_quantity,
            previous_stock=previous_stock,
            new_stock=new_stock,
            reason=payload.reason,
        )
        self.db.commit()
        self.db.refresh(movement)
        return PartStockMovementRead.model_validate(movement)

    def listar_movimentacoes(self, part_id: int) -> list[PartStockMovementRead]:
        if not self.part_repository.buscar_por_id(part_id):
            raise NotFoundException("Peça não encontrada")
        return [PartStockMovementRead.model_validate(item) for item in self.part_repository.listar_movimentacoes(part_id)]
