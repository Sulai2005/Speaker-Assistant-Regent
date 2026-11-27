from abc import ABC, abstractmethod
from dataclasses import dataclass
from app.schemas import KnowledgeCard, SourceReference


@dataclass
class DetectedConcept:
    concept_id: str
    topic: str
    trigger: str
    query: str


class LLMProvider(ABC):
    """Interface for concept detection, card synthesis, and follow-up Q&A."""

    @abstractmethod
    async def detect_concept(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> DetectedConcept | None:
        ...

    @abstractmethod
    async def build_card(
        self, concept: DetectedConcept, sources: list[SourceReference]
    ) -> KnowledgeCard:
        ...

    @abstractmethod
    async def answer_followup(
        self, question: str, transcript: list[str], cards: list[KnowledgeCard]
    ) -> tuple[str, str]:
        """Return (answer_text, evidence_status)."""
        ...
