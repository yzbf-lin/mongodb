from fastapi import APIRouter

from backend.core.conf import settings
from .v1.health import router as health_router

v1 = APIRouter(prefix=f'{settings.FASTAPI_API_V1_PATH}/mongodb', tags=['MongoDB 数据访问插件'])
v1.include_router(health_router)
