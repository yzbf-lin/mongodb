from typing import Annotated

from fastapi import Depends, Request

from .core.client import MongoDBRuntime


def get_mongodb_runtime(request: Request) -> MongoDBRuntime:
    runtime = getattr(request.app.state, 'mongodb_plugin', None)
    if runtime is None:
        raise RuntimeError('MongoDB 插件未启用或尚未初始化')
    return runtime


MongoDBRuntimeDep = Annotated[MongoDBRuntime, Depends(get_mongodb_runtime)]
