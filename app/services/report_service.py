from app.repositories.report_repository import ReportRepository
from app.repositories.service_order_repository import ServiceOrderRepository
from app.schemas.report import AverageServiceTimeItem, MostUsedPartItem, OrdersByStatusItem, OverdueOrderItem, TopTechnicianItem


class ReportService:
    def __init__(self, db) -> None:
        self.db = db
        self.report_repository = ReportRepository(db)
        self.order_repository = ServiceOrderRepository(db)

    def listar_ordens_por_status(self) -> list[OrdersByStatusItem]:
        return [OrdersByStatusItem(status=status, total=total) for status, total in self.report_repository.listar_ordens_por_status()]

    def listar_ordens_em_atraso(self) -> list[OverdueOrderItem]:
        orders = self.order_repository.listar_ordens_em_atraso()
        return [
            OverdueOrderItem(
                id=order.id,
                number=order.number,
                status=order.status,
                due_at=order.due_at,
                client_name=order.client.name,
                technician_name=order.technician.name if order.technician else None,
            )
            for order in orders
        ]

    def listar_tecnicos_destaque(self, limit: int = 5) -> list[TopTechnicianItem]:
        return [
            TopTechnicianItem(
                technician_id=technician_id,
                technician_name=technician_name,
                completed_orders=completed_orders,
            )
            for technician_id, technician_name, completed_orders in self.report_repository.listar_tecnicos_destaque(limit=limit)
        ]

    def listar_pecas_mais_utilizadas(self, limit: int = 5) -> list[MostUsedPartItem]:
        return [
            MostUsedPartItem(
                part_id=part_id,
                part_name=part_name,
                sku=sku,
                total_quantity=total_quantity,
            )
            for part_id, part_name, sku, total_quantity in self.report_repository.listar_pecas_mais_utilizadas(limit=limit)
        ]

    def obter_tempo_medio_atendimento(self) -> AverageServiceTimeItem:
        return AverageServiceTimeItem(average_minutes=self.report_repository.obter_tempo_medio_atendimento())
