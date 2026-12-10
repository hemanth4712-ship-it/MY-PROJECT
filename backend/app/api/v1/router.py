from fastapi import APIRouter

from app.api.v1 import (
    agents,
    analytics,
    assistant,
    auth,
    deliveries,
    emergencies,
    health,
    inventory,
    notifications,
    routes,
    settings,
    simulation,
    vehicles,
    warehouses,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(emergencies.router)
api_router.include_router(warehouses.router)
api_router.include_router(inventory.router)
api_router.include_router(vehicles.router)
api_router.include_router(deliveries.router)
api_router.include_router(agents.router)
api_router.include_router(routes.router)
api_router.include_router(simulation.router)
api_router.include_router(assistant.router)
api_router.include_router(analytics.router)
api_router.include_router(notifications.router)
api_router.include_router(settings.router)
