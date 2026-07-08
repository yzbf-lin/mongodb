# MongoDB

MongoDB 数据访问插件提供 MongoDB 连接配置、生命周期管理、Beanie 文档注册和插件内依赖注入能力

业务插件或项目代码通过配置文档类路径接入自己的 MongoDB 文档对象，MongoDB 不会被注册为 FBA core database type

## Plugin Type

App-level plugin

## Configuration

在 `.env` 中添加以下内容

```dotenv
MONGODB_PLUGIN_ENABLED=false
MONGODB_URI='mongodb://user:password@127.0.0.1:27017/database?authSource=database'
MONGODB_DATABASE='database'
MONGODB_DOCUMENT_MODELS=''
```

`plugin.toml` 的 `[settings]` 中包含以下内容

```toml
MONGODB_PLUGIN_ENABLED = false
MONGODB_BACKEND = 'beanie'
MONGODB_URI = 'mongodb://127.0.0.1:27017'
MONGODB_DATABASE = 'fba_mongodb_plugin'
MONGODB_APPNAME = 'fba_mongodb_plugin'
MONGODB_SERVER_SELECTION_TIMEOUT_MS = 5000
MONGODB_ALLOW_INDEX_DROPPING = false
MONGODB_DOCUMENT_MODELS = ''
```

不需要额外修改 `backend/core/conf.py`，插件通过 `.env` 和 `plugin.toml` 的 `[settings]` 加载配置

## Usage

1. 在项目或业务插件中定义 Beanie `Document`
2. 将文档类路径写入 `MONGODB_DOCUMENT_MODELS`
3. 启用插件并同步插件依赖
4. 在业务 repository 或 service 中通过依赖注入获取 MongoDB 运行对象

## Uninstall

移除插件目录，清理使用该插件的业务导入、文档类配置和依赖注入集成

移除 `.env` 与 `plugin.toml` 中和 MongoDB 插件相关的配置

## Contact

Author: yzbf
