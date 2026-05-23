from datetime import datetime, timezone

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.enums import ServiceOrderStatus, StockMovementType
from app.models.service_order import OrderPart
from app.repositories.client_repository import ClientRepository
from app.repositories.part_repository import PartRepository
from app.repositories.service_order_repository import ACTIVE_STATUSES, ServiceOrderRepository
from app.repositories.user_repository import UserRepository
from app.schemas.client import ClientRead
from app.schemas.part import OrderPartRead
from app.schemas.service_order import (
    AddPartRequest,
    AssignTechnicianRequest,
    CancelOrderRequest,
    CloseOrderRequest,
    ServiceOrderCreate,
    ServiceOrderHistoryRead,
    ServiceOrderRead,
    ServiceOrderUpdate,
    StatusUpdateRequest,
)
from app.schemas.user import UserSummary


class ServiceOrderService:
    def __init__(self, db) -> None:
        self.db = db
        self.order_repository = ServiceOrderRepository(db)
        self.client_repository = ClientRepository(db)
        self.user_repository = UserRepository(db)
        self.part_repository = PartRepository(db)

    def listar(self, **filters) -> list[ServiceOrderRead]:
        orders = self.order_repository.listar(**filters)
        return [self._serializar_ordem(order) for order in orders]

    def obter(self, order_id: int) -> ServiceOrderRead:
        return self._serializar_ordem(self._obter_ordem(order_id))

    def criar(self, payload: ServiceOrderCreate, ator_id: int | None) -> ServiceOrderRead:
        if not self.client_repository.buscar_por_id(payload.client_id):
            raise NotFoundException("Cliente não encontrado")
        self._validar_prazo(payload.due_at)

        technician_id = None
        if payload.technician_id:
            technician = self.user_repository.buscar_tecnico_ativo(payload.technician_id)
            if not technician:
                raise BadRequestException("Técnico informado não está disponível")
            self._garantir_capacidade_do_tecnico(technician.id)
            technician_id = technician.id

        order = self.order_repository.criar(
            number="PENDENTE",
            client_id=payload.client_id,
            technician_id=technician_id,
            equipment=payload.equipment,
            problem_description=payload.problem_description,
            status=ServiceOrderStatus.OPEN,
            priority=payload.priority,
            due_at=payload.due_at,
            cancelled_reason=None,
        )
        self.db.flush()
        order.number = f"OS-{datetime.now(timezone.utc):%Y%m%d}-{order.id:04d}"
        self.order_repository.adicionar_historico(
            service_order_id=order.id,
            changed_by_user_id=ator_id,
            from_status=None,
            to_status=ServiceOrderStatus.OPEN,
            notes="Ordem de serviço aberta",
        )
        self.db.commit()
        return self.obter(order.id)

    def atualizar(self, order_id: int, payload: ServiceOrderUpdate) -> ServiceOrderRead:
        order = self._obter_ordem(order_id)
        self._garantir_edicao(order)

        if payload.due_at is not None:
            self._validar_prazo(payload.due_at)
            order.due_at = payload.due_at

        for field in ("equipment", "problem_description", "priority"):
            value = getattr(payload, field)
            if value is not None:
                setattr(order, field, value)

        self.db.commit()
        return self.obter(order.id)

    def atribuir_tecnico(self, order_id: int, payload: AssignTechnicianRequest) -> ServiceOrderRead:
        order = self._obter_ordem(order_id)
        self._garantir_edicao(order)

        technician = self.user_repository.buscar_tecnico_ativo(payload.technician_id)
        if not technician:
            raise BadRequestException("Técnico informado não está disponível")
        self._garantir_capacidade_do_tecnico(technician.id, exclude_order_id=order.id)

        order.technician_id = technician.id
        self.db.commit()
        return self.obter(order.id)

    def atualizar_status(self, order_id: int, payload: StatusUpdateRequest, ator_id: int | None) -> ServiceOrderRead:
        order = self._obter_ordem(order_id)
        self._garantir_edicao(order)

        if payload.status in (ServiceOrderStatus.COMPLETED, ServiceOrderStatus.CANCELLED):
            raise BadRequestException("Use os endpoints específicos para concluir ou cancelar a ordem")
        if payload.status in ACTIVE_STATUSES and not order.technician_id and payload.status != ServiceOrderStatus.OPEN:
            raise BadRequestException("A ordem precisa de técnico responsável para sair do status aberta")
        if payload.status == order.status:
            return self.obter(order.id)

        previous_status = order.status
        order.status = payload.status
        self.order_repository.adicionar_historico(
            service_order_id=order.id,
            changed_by_user_id=ator_id,
            from_status=previous_status,
            to_status=payload.status,
            notes=payload.notes,
        )
        self.db.commit()
        return self.obter(order.id)

    def concluir(self, order_id: int, payload: CloseOrderRequest, ator_id: int | None) -> ServiceOrderRead:
        order = self._obter_ordem(order_id)
        self._garantir_edicao(order)
        if not order.technician_id:
            raise BadRequestException("Uma ordem de serviço não pode ser concluída sem técnico responsável")

        previous_status = order.status
        order.status = ServiceOrderStatus.COMPLETED
        order.completed_at = datetime.now(timezone.utc)
        self.order_repository.adicionar_historico(
            service_order_id=order.id,
            changed_by_user_id=ator_id,
            from_status=previous_status,
            to_status=ServiceOrderStatus.COMPLETED,
            notes=payload.notes or "Ordem concluída",
        )
        self.db.commit()
        return self.obter(order.id)

    def cancelar(self, order_id: int, payload: CancelOrderRequest, ator_id: int | None) -> ServiceOrderRead:
        order = self._obter_ordem(order_id)
        if order.status == ServiceOrderStatus.COMPLETED:
            raise BadRequestException("Ordens concluídas não podem ser canceladas")
        if order.status == ServiceOrderStatus.CANCELLED:
            raise BadRequestException("A ordem já está cancelada")

        previous_status = order.status
        order.status = ServiceOrderStatus.CANCELLED
        order.cancelled_reason = payload.reason
        self.order_repository.adicionar_historico(
            service_order_id=order.id,
            changed_by_user_id=ator_id,
            from_status=previous_status,
            to_status=ServiceOrderStatus.CANCELLED,
            notes=payload.reason,
        )
        self.db.commit()
        return self.obter(order.id)

    def adicionar_peca(self, order_id: int, payload: AddPartRequest, ator_id: int | None) -> ServiceOrderRead:
        order = self._obter_ordem(order_id)
        self._garantir_edicao(order)
        part = self.part_repository.buscar_por_id(payload.part_id)
        if not part:
            raise NotFoundException("Peça não encontrada")
        if part.stock_quantity < payload.quantity:
            raise BadRequestException("Peça sem estoque suficiente para utilização")

        previous_stock = part.stock_quantity
        part.stock_quantity -= payload.quantity
        self.part_repository.adicionar_movimentacao(
            part_id=part.id,
            service_order_id=order.id,
            user_id=ator_id,
            movement_type=StockMovementType.OUTBOUND,
            quantity=payload.quantity,
            previous_stock=previous_stock,
            new_stock=part.stock_quantity,
            reason=f"Consumo na ordem {order.number}",
        )

        order_part = self.order_repository.buscar_peca_da_ordem(order.id, part.id)
        if order_part:
            order_part.quantity += payload.quantity
        else:
            order_part = OrderPart(
                service_order_id=order.id,
                part_id=part.id,
                quantity=payload.quantity,
                unit_price=part.unit_price,
            )
            self.db.add(order_part)

        self.db.commit()
        return self.obter(order.id)

    def listar_historico(self, order_id: int) -> list[ServiceOrderHistoryRead]:
        order = self._obter_ordem(order_id)
        return [self._serializar_historico(item) for item in order.history_entries]

    def _obter_ordem(self, order_id: int):
        order = self.order_repository.buscar_por_id(order_id)
        if not order:
            raise NotFoundException("Ordem de serviço não encontrada")
        return order

    @staticmethod
    def _validar_prazo(due_at) -> None:
        if due_at <= datetime.now(timezone.utc):
            raise BadRequestException("O prazo da ordem deve estar no futuro")

    @staticmethod
    def _garantir_edicao(order) -> None:
        if order.status == ServiceOrderStatus.COMPLETED:
            raise BadRequestException("Ordens concluídas não podem ser editadas")
        if order.status == ServiceOrderStatus.CANCELLED:
            raise BadRequestException("Ordens canceladas não podem ser editadas")

    def _garantir_capacidade_do_tecnico(self, technician_id: int, exclude_order_id: int | None = None) -> None:
        active_orders = self.order_repository.contar_ordens_ativas_do_tecnico(technician_id, exclude_order_id=exclude_order_id)
        if active_orders >= 5:
            raise BadRequestException("Cada técnico pode possuir no máximo 5 ordens simultâneas em andamento")

    def _serializar_ordem(self, order) -> ServiceOrderRead:
        return ServiceOrderRead(
            id=order.id,
            number=order.number,
            client=ClientRead.model_validate(order.client),
            equipment=order.equipment,
            problem_description=order.problem_description,
            status=order.status,
            priority=order.priority,
            technician=UserSummary.model_validate(order.technician) if order.technician else None,
            due_at=order.due_at,
            opened_at=order.opened_at,
            completed_at=order.completed_at,
            cancelled_reason=order.cancelled_reason,
            service_time_minutes=order.tempo_atendimento_minutos,
            history_entries=[self._serializar_historico(item) for item in order.history_entries],
            used_parts=[
                OrderPartRead(
                    id=item.id,
                    part_id=item.part_id,
                    part_name=item.part.name,
                    sku=item.part.sku,
                    quantity=item.quantity,
                    unit_price=item.unit_price,
                    created_at=item.created_at,
                )
                for item in order.used_parts
            ],
        )

    @staticmethod
    def _serializar_historico(item) -> ServiceOrderHistoryRead:
        return ServiceOrderHistoryRead(
            id=item.id,
            from_status=item.from_status,
            to_status=item.to_status,
            notes=item.notes,
            created_at=item.created_at,
            changed_by=UserSummary.model_validate(item.changed_by) if item.changed_by else None,
        )
