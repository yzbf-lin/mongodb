from dataclasses import dataclass
from inspect import isawaitable
from typing import Any, Literal

from .documents import load_beanie_document_models
from .settings import get_mongodb_settings


@dataclass(slots=True)
class MongoDBRuntime:
    backend: Literal['beanie', 'motor', 'odmantic']
    client: Any
    database: Any
    odm_engine: Any | None = None


def _load_beanie_runtime_dependencies():
    from beanie import init_beanie
    from pymongo import AsyncMongoClient

    return AsyncMongoClient, init_beanie


async def create_mongo_runtime() -> MongoDBRuntime | None:
    cfg = get_mongodb_settings()
    if not cfg.MONGODB_PLUGIN_ENABLED:
        return None
    if cfg.MONGODB_BACKEND != 'beanie':
        raise RuntimeError(f'MongoDB 插件暂未实现 {cfg.MONGODB_BACKEND} 后端，目前仅支持 beanie')

    client_cls, init_beanie = _load_beanie_runtime_dependencies()
    client = client_cls(
        cfg.MONGODB_URI,
        appname=cfg.MONGODB_APPNAME,
        serverSelectionTimeoutMS=cfg.MONGODB_SERVER_SELECTION_TIMEOUT_MS,
    )
    database = client.get_database(cfg.MONGODB_DATABASE)

    try:
        await database.command('ping')
        document_models = load_beanie_document_models(cfg.MONGODB_DOCUMENT_MODELS)
        if document_models:
            await init_beanie(
                database=database,
                document_models=document_models,
                allow_index_dropping=cfg.MONGODB_ALLOW_INDEX_DROPPING,
            )
    except Exception:
        close_result = client.close()
        if isawaitable(close_result):
            await close_result
        raise

    return MongoDBRuntime(backend='beanie', client=client, database=database)


async def close_mongo_runtime(runtime: MongoDBRuntime | None) -> None:
    if runtime is None:
        return

    close_result = runtime.client.close()
    if isawaitable(close_result):
        await close_result
