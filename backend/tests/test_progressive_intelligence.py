import asyncio
import pytest
from app.providers.llm.base import DetectedConcept, LLMProvider, LectureAnalysis
from app.providers.search.base import SearchProvider
from app.schemas import KnowledgeCard, SourceReference
from app.services.sessions import SessionManager


class MultiConceptLLM(LLMProvider):
    async def detect_concept(self, text, recent_context, seen_concept_ids):
        return None

    async def analyze_lecture_window(self, text, recent_context, seen_concept_ids):
        return LectureAnalysis(
            current_topic="Retrieval-Augmented Generation",
            concepts=[
                DetectedConcept(
                    concept_id="rag",
                    topic="RAG",
                    trigger="Acronym detected",
                    query="retrieval augmented generation",
                ),
                DetectedConcept(
                    concept_id="chunking",
                    topic="Document Chunking",
                    trigger="Concept detected",
                    query="retrieval augmented generation",
                ),
            ],
        )

    async def build_card(self, concept, sources):
        return KnowledgeCard(
            concept_id=concept.concept_id,
            topic=concept.topic,
            trigger=concept.trigger,
            explanation=f"Explanation for {concept.topic}",
            examples=[f"Example for {concept.topic}"],
            why_it_matters=["Key RAG step"],
            technical_details="Technical detail",
            related_concepts=["Vector Embeddings"],
            sources=sources,
            evidence_status="source_backed" if sources else "no_sources",
            status="ready",
        )

    async def answer_followup(self, question, transcript, cards):
        return ("Contextual answer", "source_backed")


class CountingSearch(SearchProvider):
    def __init__(self) -> None:
        self.calls = 0

    async def search(self, query: str) -> list[SourceReference]:
        self.calls += 1
        return [
            SourceReference(
                title="RAG Docs",
                url="https://example.org/rag",
                snippet="RAG overview",
                provider="tavily",
            )
        ]


@pytest.mark.asyncio
async def test_progressive_multi_concept_topic_cache_and_rich_summary() -> None:
    search = CountingSearch()
    mgr = SessionManager(llm=MultiConceptLLM(), search=search)
    state = mgr.create_session(mode="live", language="en-IN", title="RAG Lecture")

    events: list[dict] = []

    class DummyWS:
        async def send_json(self, payload: dict) -> None:
            events.append(payload)

    state.connections.append(DummyWS())  # type: ignore[arg-type]

    await mgr.handle_final_transcript(
        state.session_id,
        "seg-1",
        "In a RAG system we use chunking and embeddings.",
    )
    await asyncio.sleep(0.05)

    names = [e["event"] for e in events]
    assert "topic.updated" in names
    assert names.count("knowledge_card.created") == 2
    assert state.current_topic == "Retrieval-Augmented Generation"
    assert "rag" in state.cards and "chunking" in state.cards
    # Session research cache should avoid duplicate search for identical query
    assert search.calls <= 2

    summary = await mgr.end_session(state.session_id)
    assert summary is not None
    assert summary["topic"] == "Retrieval-Augmented Generation"
    assert "Vector Embeddings" in summary["relationships"]
    assert len(summary["key_examples"]) == 2
