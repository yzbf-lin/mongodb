from importlib import import_module
from typing import Any


def _load_object(path: str) -> type[Any]:
    module_path, separator, attr_name = path.partition(':')
    if not separator:
        module_path, separator, attr_name = path.rpartition('.')
    if not module_path or not attr_name:
        raise ValueError(f'无效的 MongoDB 文档类路径: {path}')

    module = import_module(module_path)
    obj = getattr(module, attr_name)
    if not isinstance(obj, type):
        raise TypeError(f'MongoDB 文档类路径必须指向类: {path}')
    return obj


def load_beanie_document_models(raw_paths: str | None) -> list[type[Any]]:
    if not raw_paths:
        return []

    return [_load_object(path.strip()) for path in raw_paths.split(',') if path.strip()]
