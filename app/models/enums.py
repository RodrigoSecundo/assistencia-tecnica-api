from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "administrador"
    TECHNICIAN = "tecnico"
    ATTENDANT = "atendente"


class ServiceOrderStatus(StrEnum):
    OPEN = "aberta"
    IN_PROGRESS = "em_andamento"
    WAITING_PARTS = "aguardando_peca"
    COMPLETED = "concluida"
    CANCELLED = "cancelada"


class ServiceOrderPriority(StrEnum):
    LOW = "baixa"
    MEDIUM = "media"
    HIGH = "alta"
    URGENT = "urgente"


class StockMovementType(StrEnum):
    INBOUND = "entrada"
    OUTBOUND = "saida"
    ADJUSTMENT = "ajuste"
