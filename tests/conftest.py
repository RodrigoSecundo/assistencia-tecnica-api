from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.security import gerar_hash_senha
from app.db.base import Base
from app.db.session import obter_db
from app.main import app
from app.models.client import Client
from app.models.enums import ServiceOrderPriority, ServiceOrderStatus, UserRole
from app.models.service_order import ServiceOrder, ServiceOrderHistory
from app.models.user import User


@pytest.fixture()
def client(tmp_path: Path):
    database_path = tmp_path / "test.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )
    SessionTesting = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def sobrescrever_obter_db():
        db = SessionTesting()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[obter_db] = sobrescrever_obter_db

    with TestClient(app) as test_client:
        yield test_client, SessionTesting

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def base_de_dados_para_testes(client):
    _, SessionTesting = client
    db = SessionTesting()
    try:
        admin = User(
            name="Admin Teste",
            email="admin@example.com",
            password_hash=gerar_hash_senha("123456"),
            role=UserRole.ADMIN,
            is_active=True,
        )
        attendant = User(
            name="Atendente Teste",
            email="atendente@example.com",
            password_hash=gerar_hash_senha("123456"),
            role=UserRole.ATTENDANT,
            is_active=True,
        )
        technician = User(
            name="Técnico Teste",
            email="tecnico@example.com",
            password_hash=gerar_hash_senha("123456"),
            role=UserRole.TECHNICIAN,
            is_active=True,
        )
        client_model = Client(
            name="Cliente Teste",
            cpf="12345678901",
            phone="11999999999",
            email="cliente@example.com",
            cep="01001000",
            street="Praça da Sé",
            number="100",
            neighborhood="Se",
            city="São Paulo",
            state="SP",
            complement=None,
            address_reference=None,
        )
        db.add_all([admin, attendant, technician, client_model])
        db.commit()
        db.refresh(attendant)
        db.refresh(technician)
        db.refresh(client_model)
        return {
            "admin": admin,
            "attendant": attendant,
            "technician": technician,
            "client": client_model,
            "session_factory": SessionTesting,
        }
    finally:
        db.close()


def autenticar_teste(test_client: TestClient, email: str, password: str) -> str:
    response = test_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def criar_ordem_teste(session_factory, client_id: int, technician_id: int | None = None):
    db = session_factory()
    try:
        order = ServiceOrder(
            number=f"OS-TESTE-{datetime.now(timezone.utc).timestamp()}",
            client_id=client_id,
            technician_id=technician_id,
            equipment="Notebook",
            problem_description="Não liga",
            status=ServiceOrderStatus.OPEN,
            priority=ServiceOrderPriority.MEDIUM,
            due_at=datetime.now(timezone.utc) + timedelta(days=2),
        )
        db.add(order)
        db.flush()
        db.add(
            ServiceOrderHistory(
                service_order_id=order.id,
                changed_by_user_id=None,
                from_status=None,
                to_status=ServiceOrderStatus.OPEN,
                notes="Criada no teste",
            )
        )
        db.commit()
        db.refresh(order)
        return order.id
    finally:
        db.close()
