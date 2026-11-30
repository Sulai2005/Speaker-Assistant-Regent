import asyncio
import json
import re
import httpx

from app.providers.llm.base import DetectedConcept, LLMProvider, LectureAnalysis
from app.schemas import EvidenceStatus, KnowledgeCard, SourceReference


class GeminiProviderError(RuntimeError):
    """Raised when Gemini API is unconfigured or fails in Live mode."""


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "concept"


class GeminiLLMProvider(LLMProvider):
    """Google AI Studio Gemini Flash provider with structured JSON output."""

    FALLBACK_MODELS = ("gemini-2.5-flash-lite", "gemini-3-flash-preview")

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.5-flash-lite",
        timeout: float = 20.0,
    ) -> None:
        self._api_key = api_key.strip()
        self._model = model.strip() or "gemini-2.5-flash-lite"
        self._timeout = timeout

    def _endpoint(self, model_name: str | None = None) -> str:
        target = model_name or self._model
        return (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{target}:generateContent?key={self._api_key}"
        )

    async def _post_generate(self, client: httpx.AsyncClient, model_name: str, payload: dict) -> httpx.Response:
        resp = await client.post(self._endpoint(model_name), json=payload)
        if resp.status_code == 503:
            await asyncio.sleep(0.8)
            resp = await client.post(self._endpoint(model_name), json=payload)
        return resp

    async def _generate_json(self, prompt: str) -> dict:
        if not self._api_key:
            raise GeminiProviderError("GEMINI_API_KEY is not set for Live mode.")

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.2,
            },
        }
        candidates = [self._model] + [m for m in self.FALLBACK_MODELS if m != self._model]
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp: httpx.Response | None = None
            for model_name in candidates:
                resp = await self._post_generate(client, model_name, payload)
                if resp.status_code not in (404, 503):
                    break
            assert resp is not None
            if resp.status_code == 429:
                raise GeminiProviderError("Gemini API rate limit exceeded (429). Please retry shortly.")
            if resp.status_code >= 400:
                raise GeminiProviderError(
                    f"Gemini API error ({resp.status_code}): {resp.text[:200]}"
                )
            data = resp.json()

        try:
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise GeminiProviderError(f"Malformed Gemini JSON response: {exc}") from exc

    async def analyze_lecture_window(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> LectureAnalysis:
        prompt = (
            "You are a real-time lecture intelligence system for college students in India.\n"
            "Analyze the latest finalized lecture transcript segment in rolling lecture context.\n"
            "Note: input comes from live browser speech-to-text and may contain phonetic misrecognitions "
            "(e.g., 'the alarms' or 'ellam' for 'LLMs / Large Language Models'). Use rolling context to "
            "infer the intended technical concept when clear.\n"
            "STRICT DEDUPLICATION: Do NOT create a new concept for variations, sub-aspects, or synonyms "
            "of already-covered concepts in seen_concept_ids (e.g., if 'large-language-models' is already "
            "covered, do NOT create 'llm-capabilities', 'large-language-models-llms', or 'llm-complexity'). "
            "Return an empty concepts list [] if nothing genuinely new and distinct was introduced.\n"
            f"seen_concept_ids: {sorted(seen_concept_ids)}\n"
            f"Rolling lecture context: {recent_context}\n"
            f"Latest segment: {text}\n\n"
            "Return JSON strictly matching:\n"
            '{"current_topic": string, "concepts": [{"concept_id": string, "topic": string, '
            '"trigger": string, "search_query": string}]}'
        )
        result = await self._generate_json(prompt)

        # Backwards-compatible support if a mocked test returns single-concept shape
        if "concepts" not in result and "should_detect" in result:
            if not result.get("should_detect"):
                return LectureAnalysis()
            topic = str(result.get("topic") or "").strip()
            if not topic:
                return LectureAnalysis()
            cid = _slugify(str(result.get("concept_id") or topic))
            if cid in seen_concept_ids:
                return LectureAnalysis(current_topic=topic)
            return LectureAnalysis(
                current_topic=topic,
                concepts=[
                    DetectedConcept(
                        concept_id=cid,
                        topic=topic,
                        trigger=str(result.get("trigger") or "Concept detected in lecture"),
                        query=str(result.get("search_query") or topic),
                    )
                ],
            )

        current_topic = str(result.get("current_topic") or "").strip()
        detected: list[DetectedConcept] = []
        local_seen = set(seen_concept_ids)
        for item in (result.get("concepts") or [])[:2]:
            topic = str(item.get("topic") or "").strip()
            if not topic:
                continue
            cid = _slugify(str(item.get("concept_id") or topic))
            if cid in local_seen:
                continue
            local_seen.add(cid)
            detected.append(
                DetectedConcept(
                    concept_id=cid,
                    topic=topic,
                    trigger=str(item.get("trigger") or "Concept detected in lecture"),
                    query=str(item.get("search_query") or topic),
                )
            )
        return LectureAnalysis(current_topic=current_topic, concepts=detected)

    async def detect_concept(
        self, text: str, recent_context: list[str], seen_concept_ids: set[str]
    ) -> DetectedConcept | None:
        analysis = await self.analyze_lecture_window(text, recent_context, seen_concept_ids)
        return analysis.concepts[0] if analysis.concepts else None

    async def build_card(
        self, concept: DetectedConcept, sources: list[SourceReference]
    ) -> KnowledgeCard:
        source_context = [
            {"title": s.title, "url": s.url, "snippet": s.snippet} for s in sources[:3]
        ]
        prompt = (
            "You are creating a clear, student-friendly knowledge card for a live lecture.\n"
            f"Topic: {concept.topic}\n"
            f"Trigger: {concept.trigger}\n"
            f"Retrieved sources: {json.dumps(source_context)}\n\n"
            "Write a concise explanation grounded in the sources if provided. Do not invent citations.\n"
            "Return JSON strictly matching:\n"
            '{"explanation": string, "examples": [string], "why_it_matters": [string], '
            '"technical_details": string, "related_concepts": [string]}'
        )
        result = await self._generate_json(prompt)
        evidence_status: EvidenceStatus = "source_backed" if sources else "no_sources"

        return KnowledgeCard(
            concept_id=concept.concept_id,
            topic=concept.topic,
            trigger=concept.trigger,
            explanation=str(result.get("explanation") or f"Overview of {concept.topic}."),
            examples=[str(x) for x in (result.get("examples") or [])[:2]],
            why_it_matters=[str(x) for x in (result.get("why_it_matters") or [])[:3]],
            technical_details=str(result.get("technical_details") or ""),
            related_concepts=[str(x) for x in (result.get("related_concepts") or [])[:4]],
            sources=sources,
            evidence_status=evidence_status,
            status="ready",
        )

    async def answer_followup(
        self, question: str, transcript: list[str], cards: list[KnowledgeCard]
    ) -> tuple[str, str]:
        card_summaries = [
            {"topic": c.topic, "explanation": c.explanation, "sources": [s.url for s in c.sources]}
            for c in cards[-5:]
        ]
        prompt = (
            "You are a helpful classroom learning assistant. Answer the student's follow-up question "
            "using the lecture transcript and detected knowledge cards. "
            "If the student asks for an explanation in Tamil or Hindi, respond clearly in that language "
            "with a simple real-world example. Keep the answer concise (2-4 sentences).\n"
            f"Recent transcript: {transcript[-8:]}\n"
            f"Knowledge cards: {json.dumps(card_summaries)}\n"
            f"Student question: {question}\n\n"
            'Return JSON strictly matching: {"answer": string}'
        )
        result = await self._generate_json(prompt)
        has_sources = any(len(c.sources) > 0 for c in cards)
        evidence_status: EvidenceStatus = "source_backed" if has_sources else "no_sources"
        return str(result.get("answer") or "No answer generated."), evidence_status
