from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, ConfigDict

from backend.core.conf import settings as fba_settings


class MongoDBPluginSettings(BaseModel):
    model_config = ConfigDict(frozen=True)

    MONGODB_PLUGIN_ENABLED: bool = False
    MONGODB_BACKEND: Literal['beanie', 'motor', 'odmantic'] = 'beanie'
    MONGODB_URI: str = 'mongodb://127.0.0.1:27017'
    MONGODB_DATABASE: str = 'fba_mongodb_plugin'
    MONGODB_APPNAME: str = 'fba_mongodb_plugin'
    MONGODB_SERVER_SELECTION_TIMEOUT_MS: int = 5000
    MONGODB_ALLOW_INDEX_DROPPING: bool = False
    MONGODB_DOCUMENT_MODELS: str = ''


@lru_cache(maxsize=1)
def get_mongodb_settings() -> MongoDBPluginSettings:
    values = {}
    for field_name, field_info in MongoDBPluginSettings.model_fields.items():
        values[field_name] = getattr(fba_settings, field_name, field_info.default)
    return MongoDBPluginSettings(**values)
