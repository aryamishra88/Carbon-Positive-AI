from fastapi import APIRouter
from app.api.v1.endpoints import health, carbon

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(health.router, prefix="", tags=["Health"])
api_router.include_router(carbon.router, prefix="", tags=["Carbon & Afforestation Calculator"])
