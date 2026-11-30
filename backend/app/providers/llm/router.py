from typing import Literal
from app.providers.llm.base import DetectedConcept, LLMProvider, LectureAnalysis
from app.schemas import KnowledgeCard, SourceReference

ProviderChoice = Literal["auto", "openrouter", "gemini"]


class FailoverLLMProvider(LLMProvider):
    """Routes Live Mode LLM calls between OpenRouter and Gemini with optional failover."""

    def __init__(
        self,
        openrouter: LLMProvider,
        gemini: LLMProvider,
        has_openrouter_key: bool,
        has_gemini_key: bool,
        mode: ProviderChoice = "auto",
    ) -> None:
        self._openrouter = openrouter
        self._gemini = gemini
        self._has_openrouter = has_openrouter_key
        self._has_gemini = has_gemini_key
        self.mode: ProviderChoice = mode

    def _ordered_providers(self) -> list[LLMProvider]:
        if self.mode == "openrouter":
            return [self._openrouter]
        if self.mode == "gemini":
            return [self._gemini]
        # Auto mode: prefer OpenRouter if configured, then Gemini (or vice versa)
        order: list[LLMProvider] = []
        if self._has_openrouter:
            order.append(self._openrouter)
        if self._has_gemini:
            order.append(self._gemini)
        return order or [self._openrouter, self._gemini]

    async def _call_with_failover(self, fn_name: str, *args):
        providers = self._ordered_providers()
        last_exc: Exception | None = None
        for provider in providers:
            try:
                return await getattr(provider, fn_name)(*args)
            except Exception as exc:
                last_exc = exc
                continue
        assert last_exc is not None
        raise last_exc

    async def detect_concept(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> DetectedConcept | None:
        return await self._call_with_failover("detect_concept", text, recent_context, seen_concept_ids)

    async def analyze_lecture_window(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> LectureAnalysis:
        return await self._call_with_failover(
            "analyze_lecture_window", text, recent_context, seen_concept_ids
        )

    async def build_card(
        self, concept: DetectedConcept, sources: list[SourceReference]
    ) -> KnowledgeCard:
        return await self._call_with_failover("build_card", concept, sources)

    async def answer_followup(
        self, question: str, transcript: list[str], cards: list[KnowledgeCard]
    ) -> tuple[str, str]:
        return await self._call_with_failover("answer_followup", question, transcript, cards)
