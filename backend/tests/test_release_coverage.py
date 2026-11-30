import asyncio
import httpx
import pytest
from fastapi.testclient import TestClient

from app.main import app, settings
from app.providers.llm.gemini import GeminiLLMProvider, GeminiProviderError
from app.providers.search.tavily import TavilySearchProvider
from app.providers.search.wikipedia import ChainedSearchProvider, WikipediaSearchProvider
from app.schemas import KnowledgeCard, SourceReference


client = TestClient(app)


def test_provider_status_never_exposes_raw_keys() -> None:
    res = client.get("/api/providers/status")
    assert res.status_code == 200
    body = res.text
    if settings.gemini_api_key:
        assert settings.gemini_api_key not in body
    if settings.tavily_api_key:
        assert settings.tavily_api_key not in body
    providers = res.json()["providers"]
    assert providers["llm"]["status"] in ("configured", "key not set")
    assert providers["search"]["status"] in ("configured", "key not set")


def test_websocket_reconnect_and_invalid_json_handling() -> None:
    res = client.post(
        "/api/sessions",
        json={"mode": "demo", "language": "en-IN", "title": "RAG Lecture"},
    )
    assert res.status_code == 200
    sid = res.json()["session_id"]
    assert res.json()["title"] == "RAG Lecture"

    with client.websocket_connect(f"/ws/session/{sid}") as ws:
        started = ws.receive_json()
        assert started["event"] == "session.started"

        # Malformed JSON should return provider.error and keep connection alive
        ws.send_text("{not-json")
        err = ws.receive_json()
        assert err["event"] == "provider.error"
        assert err["provider"] == "websocket"

        ws.send_json({"event": "followup.ask", "question": "Explain embeddings"})
        req = ws.receive_json()
        ans = ws.receive_json()
        assert req["event"] == "followup.requested"
        assert ans["event"] == "followup.answered"

    # Reconnect to same session without creating duplicate session
    with client.websocket_connect(f"/ws/session/{sid}") as ws2:
        restarted = ws2.receive_json()
        assert restarted["event"] == "session.started"
        assert restarted["session_id"] == sid


@pytest.mark.asyncio
async def test_gemini_success_malformed_timeout_and_rate_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    provider = GeminiLLMProvider(api_key="dummy-key", model="gemini-2.5-flash")

    class FakeResp:
        def __init__(self, status_code: int, payload: dict | None = None, text: str = "") -> None:
            self.status_code = status_code
            self._payload = payload or {}
            self.text = text

        def json(self) -> dict:
            return self._payload

    # 1. Success
    class SuccessClient:
        def __init__(self, *a, **kw): ...
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, *a, **kw):
            return FakeResp(200, {
                "candidates": [{"content": {"parts": [{"text": '{"should_detect": true, "concept_id": "bm25", "topic": "BM25", "trigger": "Term", "search_query": "BM25"}'}]}}]
            })

    monkeypatch.setattr(httpx, "AsyncClient", SuccessClient)
    concept = await provider.detect_concept("We also compare BM25.", [], set())
    assert concept is not None
    assert concept.concept_id == "bm25"

    # 2. Malformed JSON
    class MalformedClient(SuccessClient):
        async def post(self, *a, **kw):
            return FakeResp(200, {"candidates": [{"content": {"parts": [{"text": "not-json"}]}}]})

    monkeypatch.setattr(httpx, "AsyncClient", MalformedClient)
    with pytest.raises(GeminiProviderError, match="Malformed Gemini JSON"):
        await provider.detect_concept("Test", [], set())

    # 3. 429 Rate Limit
    class RateLimitClient(SuccessClient):
        async def post(self, *a, **kw):
            return FakeResp(429, text="quota exceeded")

    monkeypatch.setattr(httpx, "AsyncClient", RateLimitClient)
    with pytest.raises(GeminiProviderError, match="429"):
        await provider.detect_concept("Test", [], set())

    # 4. Timeout
    class TimeoutClient(SuccessClient):
        async def post(self, *a, **kw):
            raise httpx.TimeoutException("timed out")

    monkeypatch.setattr(httpx, "AsyncClient", TimeoutClient)
    with pytest.raises(httpx.TimeoutException):
        await provider.detect_concept("Test", [], set())


@pytest.mark.asyncio
async def test_tavily_success_and_all_search_fail(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeTavilyResp:
        status_code = 200
        def raise_for_status(self): ...
        def json(self):
            return {"results": [{"title": "Official Docs", "url": "https://example.org/docs", "content": "Snippet"}]}

    class FakeClient:
        def __init__(self, *a, **kw): ...
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def post(self, *a, **kw): return FakeTavilyResp()
        async def get(self, *a, **kw): raise RuntimeError("Wikipedia down")

    monkeypatch.setattr(httpx, "AsyncClient", FakeClient)
    tavily = TavilySearchProvider(api_key="tvly-test")
    res = await tavily.search("vector embeddings")
    assert len(res) == 1
    assert res[0].provider == "tavily"

    # All search providers failing
    class FailingTavily(TavilySearchProvider):
        async def search(self, query: str) -> list[SourceReference]:
            raise RuntimeError("Tavily down")

    chained = ChainedSearchProvider(
        primary=FailingTavily(api_key="x"),
        fallback=WikipediaSearchProvider(),
    )
    with pytest.raises(RuntimeError, match="Wikipedia down"):
        await chained.search("vector embeddings")


@pytest.mark.asyncio
async def test_openrouter_and_failover_router() -> None:
    from app.providers.llm.mock import MockLLMProvider
    from app.providers.llm.openrouter import OpenRouterLLMProvider, OpenRouterProviderError
    from app.providers.llm.router import FailoverLLMProvider

    or_empty = OpenRouterLLMProvider(api_key="")
    with pytest.raises(OpenRouterProviderError, match="OPENROUTER_API_KEY is not set"):
        await or_empty.detect_concept("test", [], set())

    # Failover router should fall back from failing primary to secondary
    router = FailoverLLMProvider(
        openrouter=or_empty,
        gemini=MockLLMProvider(),
        has_openrouter_key=True,
        has_gemini_key=True,
        mode="auto",
    )
    c = await router.detect_concept("Today we use vector embeddings.", [], set())
    assert c is not None
    assert c.concept_id == "vector-embeddings"

    # Provider selection endpoint
    sel = client.post(
        "/api/providers/select",
        json={"provider": "openrouter", "openrouter_model": "meta-llama/llama-3.3-70b-instruct:free"},
    )
    assert sel.status_code == 200
    assert sel.json()["active_llm_provider"] == "openrouter"
    assert sel.json()["openrouter_model"] == "meta-llama/llama-3.3-70b-instruct:free"
    # Restore auto
    client.post("/api/providers/select", json={"provider": "auto"})
