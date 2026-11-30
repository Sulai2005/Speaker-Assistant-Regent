from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from app.schemas import KnowledgeCard, SourceReference


@dataclass
class DetectedConcept:
    concept_id: str
    topic: str
    trigger: str
    query: str


@dataclass
class LectureAnalysis:
    current_topic: str = ""
    concepts: list[DetectedConcept] = field(default_factory=list)


class LLMProvider(ABC):
    """Interface for concept detection, card synthesis, and follow-up Q&A."""

    @abstractmethod
    async def detect_concept(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> DetectedConcept | None:
        ...

    async def analyze_lecture_window(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> LectureAnalysis:
        """Progressive window analysis returning topic + up to N new concepts."""
        concept = await self.detect_concept(text, recent_context, seen_concept_ids)
        return LectureAnalysis(
            current_topic=concept.topic if concept else "",
            concepts=[concept] if concept else [],
        )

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
