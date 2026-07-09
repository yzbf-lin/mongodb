# MongoDB

MongoDB 数据访问插件提供 MongoDB 连接、生命周期管理、Beanie 初始化和文档类加载能力

插件只提供初始化入口，不持有全局配置，也不决定应用启动时机

## Plugin Type

Ability-only plugin

## Configuration

本插件不要求固定 `.env` 键

使用者在自己的项目、业务插件或配置中心保存 MongoDB 连接信息，并在调用初始化入口时传入 `MongoDBRuntimeConfig`

本插件不要求在 `backend/core/conf.py` 中添加插件级全局字段

## Usage

1. 方式一：调用方显式初始化

   在使用者项目中定义 Beanie `Document`，构造 `MongoDBRuntimeConfig`，调用 `create_mongo_runtime` 创建运行对象，并在调用方自己的资源管理逻辑中保存和关闭运行对象

   ```python
   import asyncio

   from backend.plugin.mongodb import (
       MongoDBRuntimeConfig,
       close_mongo_runtime,
       create_mongo_runtime,
       load_beanie_document_models,
   )


   async def main() -> None:
       runtime = await create_mongo_runtime(
           MongoDBRuntimeConfig(
               uri='mongodb://user:password@127.0.0.1:27017/database?authSource=database',
               database='database',
               appname='my-service',
           ),
           document_models=load_beanie_document_models(
               'backend.app.demo.documents.UserDocument'
           ),
       )
       try:
           collections = await runtime.database.list_collection_names()
           print(collections)
       finally:
           await close_mongo_runtime(runtime)


   asyncio.run(main())
   ```

2. 方式二：FastAPI lifespan 集成

   在使用者项目自己的 lifespan 或 hooks 中读取本地配置，构造 `MongoDBRuntimeConfig`，应用启动时调用 `create_mongo_runtime`，应用关闭时调用 `close_mongo_runtime`

   ```python
   from contextlib import asynccontextmanager

   from fastapi import FastAPI

   from backend.plugin.mongodb import (
       MongoDBRuntimeConfig,
       close_mongo_runtime,
       create_mongo_runtime,
       load_beanie_document_models,
   )


   @asynccontextmanager
   async def lifespan(app: FastAPI):
       runtime = await create_mongo_runtime(
           MongoDBRuntimeConfig(
               uri='mongodb://user:password@127.0.0.1:27017/database?authSource=database',
               database='database',
               appname='my-api',
           ),
           document_models=load_beanie_document_models(
               'backend.app.demo.documents.UserDocument'
           ),
       )
       app.state.mongodb_runtime = runtime
       try:
           yield
       finally:
           await close_mongo_runtime(runtime)
           app.state.mongodb_runtime = None


   app = FastAPI(lifespan=lifespan)
   ```

两种方式都由使用者决定配置来源、文档类列表、启用条件和运行对象保存位置

## Uninstall

移除插件目录，清理使用者项目中对初始化入口、文档类加载和运行对象的集成

移除使用者项目中自行维护的 MongoDB 连接配置

## Contact

Author: yzbf
