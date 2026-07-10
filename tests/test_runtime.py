import asyncio

import pytest

from core import client as client_module
from core.client import MongoDBRuntimeConfig


class FakeDatabase:
    def __init__(self) -> None:
        self.commands: list[str] = []

    async def command(self, name: str) -> None:
        self.commands.append(name)


class FakeMongoClient:
    def __init__(
        self, uri: str, *, appname: str, serverSelectionTimeoutMS: int
    ) -> None:
        self.uri = uri
        self.appname = appname
        self.server_selection_timeout_ms = serverSelectionTimeoutMS
        self.database = FakeDatabase()
        self.closed = False

    def get_database(self, name: str) -> FakeDatabase:
        self.database.name = name
        return self.database

    def close(self) -> None:
        self.closed = True


def test_create_runtime_uses_explicit_config(monkeypatch):
    init_calls = []

    async def fake_init_beanie(**kwargs):
        init_calls.append(kwargs)

    monkeypatch.setattr(
        client_module,
        "_load_beanie_runtime_dependencies",
        lambda: (FakeMongoClient, fake_init_beanie),
    )

    runtime = asyncio.run(
        client_module.create_mongo_runtime(
            MongoDBRuntimeConfig(
                uri="mongodb://unit-test",
                database="plugin_test",
                appname="unit-test-app",
                server_selection_timeout_ms=123,
                allow_index_dropping=True,
            ),
            document_models=["user_role_doc"],
        )
    )

    assert runtime.backend == "beanie"
    assert runtime.client.uri == "mongodb://unit-test"
    assert runtime.client.appname == "unit-test-app"
    assert runtime.client.server_selection_timeout_ms == 123
    assert runtime.database.name == "plugin_test"
    assert runtime.database.commands == ["ping"]
    assert init_calls == [
        {
            "database": runtime.database,
            "document_models": ["user_role_doc"],
            "allow_index_dropping": True,
        }
    ]


def test_create_runtime_rejects_unimplemented_backend():
    config = MongoDBRuntimeConfig(
        uri="mongodb://unit-test", database="plugin_test", backend="motor"
    )

    with pytest.raises(RuntimeError, match="仅支持 beanie"):
        asyncio.run(client_module.create_mongo_runtime(config))


def test_create_runtime_closes_client_when_database_selection_fails(monkeypatch):
    clients = []

    class InvalidDatabaseClient(FakeMongoClient):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            clients.append(self)

        def get_database(self, name: str) -> FakeDatabase:
            raise ValueError(f"invalid database: {name}")

    async def fake_init_beanie(**kwargs):
        raise AssertionError("init_beanie should not be called")

    monkeypatch.setattr(
        client_module,
        "_load_beanie_runtime_dependencies",
        lambda: (InvalidDatabaseClient, fake_init_beanie),
    )

    with pytest.raises(ValueError, match="invalid database"):
        asyncio.run(
            client_module.create_mongo_runtime(
                MongoDBRuntimeConfig(
                    uri="mongodb://unit-test", database="invalid/database"
                )
            )
        )

    assert len(clients) == 1
    assert clients[0].closed is True


def test_create_runtime_closes_client_when_ping_is_cancelled(monkeypatch):
    clients = []

    class BlockingDatabase(FakeDatabase):
        def __init__(self, started: asyncio.Event) -> None:
            super().__init__()
            self._started = started

        async def command(self, name: str) -> None:
            self.commands.append(name)
            self._started.set()
            await asyncio.Event().wait()

    async def run_test():
        started = asyncio.Event()

        class BlockingClient(FakeMongoClient):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.database = BlockingDatabase(started)
                clients.append(self)

        async def fake_init_beanie(**kwargs):
            raise AssertionError("init_beanie should not be called")

        monkeypatch.setattr(
            client_module,
            "_load_beanie_runtime_dependencies",
            lambda: (BlockingClient, fake_init_beanie),
        )

        task = asyncio.create_task(
            client_module.create_mongo_runtime(
                MongoDBRuntimeConfig(uri="mongodb://unit-test", database="plugin_test")
            )
        )
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(run_test())

    assert len(clients) == 1
    assert clients[0].closed is True


def test_create_runtime_closes_client_when_beanie_init_is_cancelled(monkeypatch):
    clients = []

    async def run_test():
        started = asyncio.Event()

        class TrackingClient(FakeMongoClient):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                clients.append(self)

        async def blocking_init_beanie(**kwargs):
            started.set()
            await asyncio.Event().wait()

        monkeypatch.setattr(
            client_module,
            "_load_beanie_runtime_dependencies",
            lambda: (TrackingClient, blocking_init_beanie),
        )

        task = asyncio.create_task(
            client_module.create_mongo_runtime(
                MongoDBRuntimeConfig(uri="mongodb://unit-test", database="plugin_test"),
                document_models=["user_role_doc"],
            )
        )
        await started.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

    asyncio.run(run_test())

    assert len(clients) == 1
    assert clients[0].closed is True
