import asyncio
import pytest

from app.providers.llm.gemini import GeminiLLMProvider, GeminiProviderError
from app.providers.llm.mock import MockLLMProvider
from app.providers.search.base import SearchProvider
from app.providers.search.mock import MockSearchProvider
from app.providers.search.wikipedia import ChainedSearchProvider
from app.schemas import SourceReference
from app.services.sessions import SessionManager


class FailingPrimarySearch(SearchProvider):
    async def search(self, query: str) -> list[SourceReference]:
        raise RuntimeError("Tavily quota exceeded")


class StubWikipediaSearch(SearchProvider):
    async def search(self, query: str) -> list[SourceReference]:
        return [
            SourceReference(
                title="Wikipedia — Vector database",
                url="https://en.wikipedia.org/wiki/Vector_database",
                snippet="A vector database stores high-dimensional vectors.",
                provider="wikipedia",
            )
        ]


@pytest.mark.asyncio
async def test_gemini_without_key_raises_error_never_mocks() -> None:
    provider = GeminiLLMProvider(api_key="")
    with pytest.raises(GeminiProviderError, match="GEMINI_API_KEY is not set"):
        await provider.detect_concept("What is RAG?", [], set())


@pytest.mark.asyncio
async def test_live_mode_emits_provider_error_without_mock_fallback() -> None:
    mgr = SessionManager(
        llm=MockLLMProvider(),
        search=MockSearchProvider(),
        live_llm=GeminiLLMProvider(api_key=""),
        live_search=MockSearchProvider(),
    )
    state = mgr.create_session(mode="live", language="en-IN")
    events: list[dict] = []

    class DummyWS:
        async def send_json(self, payload: dict) -> None:
            events.append(payload)

    state.connections.append(DummyWS())  # type: ignore[arg-type]

    concept = await mgr.handle_final_transcript(
        state.session_id, "live-seg-1", "Let us discuss vector embeddings."
    )
    assert concept is None
    assert len(state.cards) == 0
    assert any(e["event"] == "provider.error" and e["provider"] == "llm" for e in events)


@pytest.mark.asyncio
async def test_chained_search_falls_back_to_wikipedia() -> None:
    chained = ChainedSearchProvider(
        primary=FailingPrimarySearch(),
        fallback=StubWikipediaSearch(),
    )
    results = await chained.search("vector database")
    assert len(results) == 1
    assert results[0].provider == "wikipedia"
    assert "wikipedia.org" in results[0].url


@pytest.mark.asyncio
async def test_live_mode_no_sources_sets_no_sources_status(monkeypatch: pytest.MonkeyPatch) -> None:
    provider = GeminiLLMProvider(api_key="test-key")

    async def fake_generate_json(prompt: str) -> dict:
        if "Rolling lecture context" in prompt:
            return {
                "current_topic": "Retrieval-Augmented Generation",
                "concepts": [
                    {
                        "concept_id": "rag",
                        "topic": "Retrieval-Augmented Generation",
                        "trigger": "Unfamiliar acronym detected",
                        "search_query": "Retrieval-Augmented Generation",
                    }
                ],
            }
        return {
            "explanation": "RAG combines retrieval with LLM generation.",
            "examples": ["Fetching lecture notes before answering."],
            "why_it_matters": ["Reduces hallucinations."],
        }

    monkeypatch.setattr(provider, "_generate_json", fake_generate_json)

    class EmptySearch(SearchProvider):
        async def search(self, query: str) -> list[SourceReference]:
            return []

    mgr = SessionManager(
        llm=MockLLMProvider(),
        search=MockSearchProvider(),
        live_llm=provider,
        live_search=EmptySearch(),
    )
    state = mgr.create_session(mode="live", language="en-IN")
    await mgr.handle_final_transcript(state.session_id, "seg-rag", "Today we cover RAG.")
    await asyncio.sleep(0.05)

    assert "rag" in state.cards
    assert state.cards["rag"].evidence_status == "no_sources"
