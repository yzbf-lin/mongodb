from fastapi import APIRouter

from backend.common.response.response_schema import ResponseSchemaModel, response_base
from ...core.settings import get_mongodb_settings

router = APIRouter()


@router.get('/health', summary='MongoDB 插件健康检查')
async def health() -> ResponseSchemaModel[dict[str, str | bool]]:
    cfg = get_mongodb_settings()
    return response_base.success(
        data={
            'enabled': cfg.MONGODB_PLUGIN_ENABLED,
            'backend': cfg.MONGODB_BACKEND,
            'database': cfg.MONGODB_DATABASE,
        }
    )
