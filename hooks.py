from contextlib import asynccontextmanager

from fastapi import FastAPI

from .core.client import close_mongo_runtime, create_mongo_runtime


async def setup(app: FastAPI) -> None:
    if not hasattr(app.state, 'mongodb_plugin'):
        app.state.mongodb_plugin = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    runtime = await create_mongo_runtime()
    app.state.mongodb_plugin = runtime
    try:
        yield
    finally:
        await close_mongo_runtime(runtime)
        app.state.mongodb_plugin = None
