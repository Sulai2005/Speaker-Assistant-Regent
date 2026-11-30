import json
import re
import httpx

from app.providers.llm.base import DetectedConcept, LLMProvider, LectureAnalysis
from app.schemas import EvidenceStatus, KnowledgeCard, SourceReference


class OpenRouterProviderError(RuntimeError):
    """Raised when OpenRouter API is unconfigured or fails in Live mode."""


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "concept"


def _extract_json(raw: str) -> dict:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


class OpenRouterLLMProvider(LLMProvider):
    """OpenRouter Chat Completions provider (supports free-tier models)."""

    def __init__(
        self,
        api_key: str,
        model: str = "baidu/ernie-5.5-flash-preview:free",
        timeout: float = 25.0,
    ) -> None:
        self._api_key = api_key.strip()
        self._model = model.strip() or "baidu/ernie-5.5-flash-preview:free"
        self._timeout = timeout

    @property
    def model(self) -> str:
        return self._model

    @model.setter
    def model(self, value: str) -> None:
        if value.strip():
            self._model = value.strip()

    async def _generate_json(self, prompt: str) -> dict:
        if not self._api_key:
            raise OpenRouterProviderError("OPENROUTER_API_KEY is not set for Live mode.")

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/Sulai2005/Speaker-Assistant-Regent",
            "X-Title": "Speaker Assistant | Regent",
        }
        payload = {
            "model": self._model,
            "messages": [
                {
                    "role": "system",
                    "content": "Respond with valid JSON only. No markdown fences or extra commentary.",
                },
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
            )
            if resp.status_code == 429:
                raise OpenRouterProviderError("OpenRouter rate limit exceeded (429). Please retry shortly.")
            if resp.status_code >= 400:
                raise OpenRouterProviderError(
                    f"OpenRouter API error ({resp.status_code}): {resp.text[:200]}"
                )
            data = resp.json()

        try:
            content = data["choices"][0]["message"]["content"]
            return _extract_json(content)
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise OpenRouterProviderError(f"Malformed OpenRouter JSON response: {exc}") from exc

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
            "of already-covered concepts in seen_concept_ids.\n"
            f"seen_concept_ids: {sorted(seen_concept_ids)}\n"
            f"Rolling lecture context: {recent_context}\n"
            f"Latest segment: {text}\n\n"
            "Return JSON strictly matching:\n"
            '{"current_topic": string, "concepts": [{"concept_id": string, "topic": string, '
            '"trigger": string, "search_query": string}]}'
        )
        result = await self._generate_json(prompt)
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
