import asyncio

from dataclasses import dataclass
from inspect import isawaitable
from typing import Any, Literal


@dataclass(slots=True)
class MongoDBRuntimeConfig:
    uri: str
    database: str
    backend: Literal["beanie", "motor", "odmantic"] = "beanie"
    appname: str = "fba_mongodb_plugin"
    server_selection_timeout_ms: int = 5000
    allow_index_dropping: bool = False


@dataclass(slots=True)
class MongoDBRuntime:
    backend: Literal["beanie", "motor", "odmantic"]
    client: Any
    database: Any
    odm_engine: Any | None = None


def _load_beanie_runtime_dependencies():
    from beanie import init_beanie
    from pymongo import AsyncMongoClient

    return AsyncMongoClient, init_beanie


async def _close_client(client: Any) -> None:
    close_result = client.close()
    if isawaitable(close_result):
        await asyncio.shield(close_result)


async def create_mongo_runtime(
    config: MongoDBRuntimeConfig,
    *,
    document_models: list[type[Any]] | None = None,
) -> MongoDBRuntime:
    if config.backend != "beanie":
        raise RuntimeError(
            f"MongoDB 插件暂未实现 {config.backend} 后端，目前仅支持 beanie"
        )

    client_cls, init_beanie = _load_beanie_runtime_dependencies()
    client = client_cls(
        config.uri,
        appname=config.appname,
        serverSelectionTimeoutMS=config.server_selection_timeout_ms,
    )
    try:
        database = client.get_database(config.database)
        await database.command("ping")
        if document_models:
            await init_beanie(
                database=database,
                document_models=document_models,
                allow_index_dropping=config.allow_index_dropping,
            )
    except BaseException:
        try:
            await _close_client(client)
        except BaseException:
            pass
        raise

    return MongoDBRuntime(backend="beanie", client=client, database=database)


async def close_mongo_runtime(runtime: MongoDBRuntime | None) -> None:
    if runtime is None:
        return

    await _close_client(runtime.client)
