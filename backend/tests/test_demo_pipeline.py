import asyncio
import pytest
from fastapi.testclient import TestClient

from app.main import app, session_manager
from app.providers.llm.mock import MockLLMProvider
from app.providers.search.base import SearchProvider
from app.schemas import SourceReference
from app.services.sessions import SessionManager


client = TestClient(app)


class FailingSearchProvider(SearchProvider):
    async def search(self, query: str) -> list[SourceReference]:
        raise RuntimeError("Simulated search timeout")


class SlowSearchProvider(SearchProvider):
    async def search(self, query: str) -> list[SourceReference]:
        await asyncio.sleep(0.2)
        return []


def test_health_and_provider_status_without_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.main import settings

    monkeypatch.setattr(settings, "gemini_api_key", "")
    monkeypatch.setattr(settings, "openrouter_api_key", "")
    monkeypatch.setattr(settings, "tavily_api_key", "")

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ok"

    status_res = client.get("/api/providers/status")
    assert status_res.status_code == 200
    providers = status_res.json()["providers"]
    assert providers["llm"]["status"] == "key not set"
    assert providers["search"]["status"] == "key not set"


def test_missing_session_returns_404() -> None:
    res = client.get("/api/sessions/does-not-exist")
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_partial_transcript_does_not_trigger_detection() -> None:
    state = session_manager.create_session(mode="demo", language="en-IN")
    await session_manager.handle_partial_transcript(
        state.session_id, "seg-partial", "vector embeddings are cool"
    )
    assert len(state.transcript) == 0
    assert len(state.seen_concept_ids) == 0
    assert len(state.cards) == 0


@pytest.mark.asyncio
async def test_unified_pipeline_detection_dedupe_and_followup() -> None:
    state = session_manager.create_session(mode="demo", language="en-IN")

    c1 = await session_manager.handle_final_transcript(
        state.session_id,
        "seg-1",
        "Today we use vector embeddings to represent text as numbers.",
    )
    assert c1 is not None
    assert c1.concept_id == "vector-embeddings"

    # Repeated mention should be deduplicated
    c2 = await session_manager.handle_final_transcript(
        state.session_id,
        "seg-2",
        "Embeddings help us compare similarity.",
    )
    assert c2 is None

    await asyncio.sleep(0.05)
    assert "vector-embeddings" in state.cards
    assert state.cards["vector-embeddings"].evidence_status == "demo"

    followup = await session_manager.handle_followup(
        state.session_id, "Explain this in Tamil"
    )
    assert followup is not None
    assert followup.evidence_status == "demo"
    assert len(followup.answer) > 10


@pytest.mark.asyncio
async def test_research_failure_emits_event_and_creates_fallback_card() -> None:
    mgr = SessionManager(llm=MockLLMProvider(), search=FailingSearchProvider())
    state = mgr.create_session(mode="demo", language="en-IN")

    events: list[dict] = []

    class DummyWS:
        async def send_json(self, payload: dict) -> None:
            events.append(payload)

    state.connections.append(DummyWS())  # type: ignore[arg-type]

    await mgr.handle_final_transcript(
        state.session_id, "seg-fail", "Let us discuss vector embeddings."
    )
    await asyncio.sleep(0.05)

    event_names = [e["event"] for e in events]
    assert "research.started" in event_names
    assert "research.failed" in event_names
    assert "knowledge_card.created" in event_names or "knowledge_card.updated" in event_names
    assert "vector-embeddings" in state.cards


@pytest.mark.asyncio
async def test_slow_research_is_non_blocking_and_end_cleans_up_tasks() -> None:
    mgr = SessionManager(llm=MockLLMProvider(), search=SlowSearchProvider())
    state = mgr.create_session(mode="demo", language="en-IN")

    # Should return immediately before SlowSearchProvider finishes
    concept = await asyncio.wait_for(
        mgr.handle_final_transcript(
            state.session_id, "seg-slow", "Let us discuss vector embeddings."
        ),
        timeout=0.05,
    )
    assert concept is not None
    assert len(state.background_tasks) == 1

    summary = await mgr.end_session(state.session_id)
    assert summary is not None
    assert state.active is False
    assert len(state.background_tasks) == 0
