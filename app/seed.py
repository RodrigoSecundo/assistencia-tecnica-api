from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from app.core.security import gerar_hash_senha
from app.db.session import SessionLocal
from app.models.client import Client
from app.models.enums import ServiceOrderPriority, ServiceOrderStatus, StockMovementType, UserRole
from app.models.part import Part, PartStockMovement
from app.models.service_order import OrderPart, ServiceOrder, ServiceOrderHistory
from app.models.user import User


def semear_dados() -> None:
    db = SessionLocal()
    try:
        if db.scalar(select(User.id).limit(1)):
            print("Carga inicial ignorada: já existem dados cadastrados.")
            return

        admin = User(
            name="Administrador",
            email="admin@assistencia.com",
            password_hash=gerar_hash_senha("admin123"),
            role=UserRole.ADMIN,
            is_active=True,
        )
        attendant = User(
            name="Atendente",
            email="atendente@assistencia.com",
            password_hash=gerar_hash_senha("atendente123"),
            role=UserRole.ATTENDANT,
            is_active=True,
        )
        technician = User(
            name="Técnico Principal",
            email="tecnico@assistencia.com",
            password_hash=gerar_hash_senha("tecnico123"),
            role=UserRole.TECHNICIAN,
            is_active=True,
        )
        db.add_all([admin, attendant, technician])
        db.flush()

        client = Client(
            name="Marina Souza",
            cpf="12345678901",
            phone="11987654321",
            email="marina.souza@example.com",
            cep="01001000",
            street="Praça da Sé",
            number="120",
            neighborhood="Se",
            city="São Paulo",
            state="SP",
            complement="Sala 2",
            address_reference="Próximo ao metrô",
        )
        db.add(client)
        db.flush()

        part = Part(
            name="Tela LCD 14 polegadas",
            sku="LCD-14-001",
            description="Peça para reposição de notebook",
            stock_quantity=12,
            minimum_stock=2,
            unit_price=Decimal("349.90"),
        )
        db.add(part)
        db.flush()

        db.add(
            PartStockMovement(
                part_id=part.id,
                service_order_id=None,
                user_id=admin.id,
                movement_type=StockMovementType.INBOUND,
                quantity=12,
                previous_stock=0,
                new_stock=12,
                reason="Carga inicial de estoque",
            )
        )

        order = ServiceOrder(
            number="OS-SEED-0001",
            client_id=client.id,
            technician_id=technician.id,
            equipment="Notebook Dell Inspiron",
            problem_description="Não liga e apresenta falha intermitente na tela",
            status=ServiceOrderStatus.IN_PROGRESS,
            priority=ServiceOrderPriority.HIGH,
            due_at=datetime.now(timezone.utc) + timedelta(days=3),
        )
        db.add(order)
        db.flush()

        db.add(
            ServiceOrderHistory(
                service_order_id=order.id,
                changed_by_user_id=attendant.id,
                from_status=None,
                to_status=ServiceOrderStatus.OPEN,
                notes="Ordem aberta no seed",
            )
        )
        db.add(
            ServiceOrderHistory(
                service_order_id=order.id,
                changed_by_user_id=technician.id,
                from_status=ServiceOrderStatus.OPEN,
                to_status=ServiceOrderStatus.IN_PROGRESS,
                notes="Equipamento em análise",
            )
        )
        db.add(
            OrderPart(
                service_order_id=order.id,
                part_id=part.id,
                quantity=1,
                unit_price=part.unit_price,
            )
        )
        db.add(
            PartStockMovement(
                part_id=part.id,
                service_order_id=order.id,
                user_id=technician.id,
                movement_type=StockMovementType.OUTBOUND,
                quantity=1,
                previous_stock=12,
                new_stock=11,
                reason="Uso na OS-SEED-0001",
            )
        )
        part.stock_quantity = 11

        db.commit()
        print("Carga inicial concluída.")
        print("Admin: admin@assistencia.com / admin123")
        print("Atendente: atendente@assistencia.com / atendente123")
        print("Técnico: tecnico@assistencia.com / tecnico123")
    finally:
        db.close()


if __name__ == "__main__":
    semear_dados()
