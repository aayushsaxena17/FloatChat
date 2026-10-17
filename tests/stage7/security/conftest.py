"""Security suite fixtures (ADR-0089): sockets denied; the app over doubles with two principals
and the offline chat service, so injection attempts reach the real validator and planner."""

import importlib.util
import socket
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from floatchat_api.jobs_api import JobsRuntime
from floatchat_api.main import create_app
from floatchat_api.quota_api import QuotaRuntime
from floatchat_core.auth import MemoryAccountStore
from floatchat_core.auth.testing import FakeIssuer
from floatchat_core.chat.pipeline import ChatService
from floatchat_core.chat.store import MemoryStore
from floatchat_core.forecast.store import MemoryForecastStore
from floatchat_core.jobs.model import JobLimits
from floatchat_core.jobs.store import MemoryJobStore
from floatchat_core.quota import (
    MemoryUsageSink,
    MemoryWindowStore,
    QuotaSettings,
    RateLimiter,
    UsageAggregator,
)
from floatchat_core.rag.corpus import build_corpus
from floatchat_core.rag.embeddings import hash_embed_many
from floatchat_core.rag.retriever import MemoryRetriever

TESTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TESTS / "stage2"))
from floatchat_core.query.limits import QueryLimits  # noqa: E402
from floatchat_core.query.plan import validate_plan  # noqa: E402
from test_api import FakeService  # noqa: E402


class ValidatingService(FakeService):
    """The Stage 2 double plus the real validator, so plans are checked as in production."""

    def query(self, payload, limits=None):
        validate_plan(payload, limits or QueryLimits())
        return super().query(payload, limits)


_spec = importlib.util.spec_from_file_location("stage4_doubles", TESTS / "stage4/doubles.py")
assert _spec is not None and _spec.loader is not None
stage4_doubles = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stage4_doubles)


@pytest.fixture(autouse=True)
def deny_sockets(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the security suite denies all Python socket connections")

    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("OPENAI_API_KEY", "")


@pytest.fixture(scope="session")
def corpus():
    documents = build_corpus()
    return documents, hash_embed_many([d.embedding_text for d in documents])


class World:
    def __init__(self, corpus) -> None:
        self.issuer = FakeIssuer()
        self.accounts = MemoryAccountStore()
        self.engine = stage4_doubles.EngineDouble()
        self.chat_store = MemoryStore()
        documents, vectors = corpus
        retriever = MemoryRetriever(documents, vectors, "hash-embed-v1")
        self.chat = ChatService(
            self.engine, stage4_doubles.offline_provider(), retriever, self.chat_store
        )
        self.jobs = MemoryJobStore()
        self.forecasts = MemoryForecastStore()
        self.storage_objects: dict[str, bytes] = {}
        quotas = QuotaRuntime(
            QuotaSettings(),
            RateLimiter(MemoryWindowStore()),
            UsageAggregator(MemoryUsageSink(), flush_seconds=0),
        )
        runtime = JobsRuntime(
            store=self.jobs,
            limits=JobLimits(),
            signing_key="k" * 32,
            storage_factory=lambda settings: self,
        )
        runtime._settings = type(  # type: ignore[assignment]
            "S", (), {"object_storage_bucket": "floatchat-dev", "artefact_signing_key": None}
        )()
        self.query_service = ValidatingService()
        self.app = create_app(
            query_service=self.query_service,
            chat_service=self.chat,
            chat_store=self.chat_store,
            jobs_runtime=runtime,
            forecast_store=self.forecasts,
            authenticator=self.issuer.authenticator(self.accounts),
            quota_runtime=quotas,
        )
        self.client = TestClient(self.app, raise_server_exceptions=False)
        self.alice = self.issuer.headers("alice", email="alice@example.org")
        self.bob = self.issuer.headers("bob", email="bob@example.org")
        self.admin = self.issuer.headers("admin")

    # a storage double for the download route
    def get_object(self, Bucket: str, Key: str):  # noqa: N803
        raise KeyError(Key)


@pytest.fixture
def world(corpus) -> World:
    return World(corpus)
