from fastapi import APIRouter

from app.api.routes import auth, clients, parts, reports, service_orders, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(clients.router)
api_router.include_router(service_orders.router)
api_router.include_router(parts.router)
api_router.include_router(reports.router)
