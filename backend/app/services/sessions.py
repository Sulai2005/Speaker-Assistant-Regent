import asyncio
import time
import uuid
from dataclasses import dataclass, field
from fastapi import WebSocket

from app.demo.scripted_lecture import DEMO_LECTURE_STEPS
from app.providers.llm.base import DetectedConcept, LLMProvider
from app.providers.search.base import SearchProvider
from app.schemas import (
    FollowUpEntry,
    KnowledgeCard,
    SessionMode,
    SessionSnapshot,
    SourceReference,
    TranscriptSegment,
    utc_now_iso,
)


@dataclass
class SessionState:
    session_id: str
    mode: SessionMode
    language: str
    title: str = "Live Lecture Session"
    current_topic: str = ""
    active: bool = True
    created_at: str = field(default_factory=utc_now_iso)
    started_monotonic: float = field(default_factory=time.monotonic)
    transcript: list[TranscriptSegment] = field(default_factory=list)
    seen_segment_ids: set[str] = field(default_factory=set)
    seen_concept_ids: set[str] = field(default_factory=set)
    cards: dict[str, KnowledgeCard] = field(default_factory=dict)
    research_cache: dict[str, list[SourceReference]] = field(default_factory=dict)
    followups: list[FollowUpEntry] = field(default_factory=list)
    connections: list[WebSocket] = field(default_factory=list)
    background_tasks: set[asyncio.Task] = field(default_factory=set)
    active_research_requests: dict[str, str] = field(default_factory=dict)
    last_llm_analyze_at: float = 0.0
    demo_task: asyncio.Task | None = None

    def to_snapshot(self) -> SessionSnapshot:
        return SessionSnapshot(
            session_id=self.session_id,
            title=self.title,
            current_topic=self.current_topic,
            mode=self.mode,
            language=self.language,
            active=self.active,
            transcript=self.transcript,
            cards=list(self.cards.values()),
            followups=self.followups,
            created_at=self.created_at,
        )


class SessionManager:
    """In-memory session orchestrator shared by Demo Mode and Live Mode."""

    def __init__(
        self,
        llm: LLMProvider,
        search: SearchProvider,
        live_llm: LLMProvider | None = None,
        live_search: SearchProvider | None = None,
    ) -> None:
        self._demo_llm = llm
        self._demo_search = search
        self._live_llm = live_llm or llm
        self._live_search = live_search or search
        self._sessions: dict[str, SessionState] = {}

    def _providers_for(self, mode: SessionMode) -> tuple[LLMProvider, SearchProvider]:
        if mode == "live":
            return self._live_llm, self._live_search
        return self._demo_llm, self._demo_search

    def create_session(
        self,
        mode: SessionMode = "live",
        language: str = "en-IN",
        title: str = "Live Lecture Session",
    ) -> SessionState:
        session_id = f"{mode}-{uuid.uuid4().hex[:8]}"
        state = SessionState(
            session_id=session_id,
            mode=mode,
            language=language,
            title=title.strip() or "Live Lecture Session",
            started_monotonic=time.monotonic(),
        )
        self._sessions[session_id] = state
        return state

    def get_session(self, session_id: str) -> SessionState | None:
        return self._sessions.get(session_id)

    async def connect_ws(self, session_id: str, ws: WebSocket) -> SessionState | None:
        state = self._sessions.get(session_id)
        if not state:
            return None
        await ws.accept()
        state.connections.append(ws)
        await ws.send_json(
            {
                "event": "session.started",
                "session_id": state.session_id,
                "mode": state.mode,
                "language": state.language,
                "title": state.title,
                "timestamp": utc_now_iso(),
            }
        )
        return state

    def disconnect_ws(self, session_id: str, ws: WebSocket) -> None:
        state = self._sessions.get(session_id)
        if state and ws in state.connections:
            state.connections.remove(ws)

    async def broadcast(self, state: SessionState, payload: dict) -> None:
        stale: list[WebSocket] = []
        for ws in list(state.connections):
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(ws)
        for ws in stale:
            if ws in state.connections:
                state.connections.remove(ws)

    async def handle_partial_transcript(
        self, session_id: str, segment_id: str, text: str
    ) -> None:
        state = self._sessions.get(session_id)
        if not state or not state.active:
            return
        await self.broadcast(
            state,
            {
                "event": "transcript.partial",
                "session_id": state.session_id,
                "segment_id": segment_id,
                "text": text,
                "timestamp": utc_now_iso(),
            },
        )

    async def handle_final_transcript(
        self, session_id: str, segment_id: str, text: str
    ) -> DetectedConcept | None:
        """Unified pipeline entry point for both Demo Mode and Live Mode."""
        state = self._sessions.get(session_id)
        if not state or not state.active:
            return None

        cleaned = text.strip()
        if not cleaned or segment_id in state.seen_segment_ids:
            return None

        state.seen_segment_ids.add(segment_id)
        segment = TranscriptSegment(segment_id=segment_id, text=cleaned, is_final=True)
        state.transcript.append(segment)

        await self.broadcast(
            state,
            {
                "event": "transcript.final",
                "session_id": state.session_id,
                "segment_id": segment.segment_id,
                "text": segment.text,
                "timestamp": segment.timestamp,
            },
        )

        llm, _ = self._providers_for(state.mode)
        if state.mode == "live":
            now = time.monotonic()
            if now - state.last_llm_analyze_at < 4.0 and len(state.transcript) > 1:
                return None
            state.last_llm_analyze_at = now

        recent_context = [seg.text for seg in state.transcript[-6:]]
        try:
            analysis = await llm.analyze_lecture_window(
                cleaned, recent_context, state.seen_concept_ids
            )
        except Exception as exc:
            await self.broadcast(
                state,
                {
                    "event": "provider.error",
                    "session_id": state.session_id,
                    "provider": "llm",
                    "message": str(exc),
                    "timestamp": utc_now_iso(),
                },
            )
            return None

        if analysis.current_topic and analysis.current_topic != state.current_topic:
            state.current_topic = analysis.current_topic
            await self.broadcast(
                state,
                {
                    "event": "topic.updated",
                    "session_id": state.session_id,
                    "topic": state.current_topic,
                    "timestamp": utc_now_iso(),
                },
            )

        first_detected: DetectedConcept | None = None
        for concept in analysis.concepts:
            if concept.concept_id in state.seen_concept_ids:
                continue
            state.seen_concept_ids.add(concept.concept_id)
            if first_detected is None:
                first_detected = concept

            await self.broadcast(
                state,
                {
                    "event": "concept.detected",
                    "session_id": state.session_id,
                    "concept_id": concept.concept_id,
                    "topic": concept.topic,
                    "trigger": concept.trigger,
                    "timestamp": utc_now_iso(),
                },
            )

            task = asyncio.create_task(self._run_research_and_card(state, concept))
            state.background_tasks.add(task)
            task.add_done_callback(state.background_tasks.discard)

        return first_detected

    async def _run_research_and_card(
        self, state: SessionState, concept: DetectedConcept
    ) -> None:
        llm, search = self._providers_for(state.mode)
        request_id = f"req-{uuid.uuid4().hex[:8]}"
        state.active_research_requests[concept.concept_id] = request_id

        await self.broadcast(
            state,
            {
                "event": "research.started",
                "session_id": state.session_id,
                "concept_id": concept.concept_id,
                "request_id": request_id,
                "timestamp": utc_now_iso(),
            },
        )

        cache_key = concept.query.strip().lower()
        if cache_key in state.research_cache:
            sources = state.research_cache[cache_key]
            await self.broadcast(
                state,
                {
                    "event": "research.completed",
                    "session_id": state.session_id,
                    "concept_id": concept.concept_id,
                    "request_id": request_id,
                    "source_count": len(sources),
                    "cached": True,
                    "timestamp": utc_now_iso(),
                },
            )
        else:
            try:
                sources = await search.search(concept.query)
                if sources:
                    state.research_cache[cache_key] = sources
                await self.broadcast(
                    state,
                    {
                        "event": "research.completed",
                        "session_id": state.session_id,
                        "concept_id": concept.concept_id,
                        "request_id": request_id,
                        "source_count": len(sources),
                        "timestamp": utc_now_iso(),
                    },
                )
            except Exception as exc:
                sources = []
                await self.broadcast(
                    state,
                    {
                        "event": "research.failed",
                        "session_id": state.session_id,
                        "concept_id": concept.concept_id,
                        "request_id": request_id,
                        "error": str(exc),
                        "timestamp": utc_now_iso(),
                    },
                )

        if not state.active or state.active_research_requests.get(concept.concept_id) != request_id:
            return

        try:
            card = await llm.build_card(concept, sources)
        except Exception as exc:
            await self.broadcast(
                state,
                {
                    "event": "provider.error",
                    "session_id": state.session_id,
                    "provider": "llm",
                    "message": str(exc),
                    "timestamp": utc_now_iso(),
                },
            )
            return

        if not state.active:
            return

        is_new = card.concept_id not in state.cards
        state.cards[card.concept_id] = card
        event_name = "knowledge_card.created" if is_new else "knowledge_card.updated"
        await self.broadcast(
            state,
            {
                "event": event_name,
                "session_id": state.session_id,
                "card": card.model_dump(),
                "timestamp": utc_now_iso(),
            },
        )

    async def handle_followup(self, session_id: str, question: str) -> FollowUpEntry | None:
        state = self._sessions.get(session_id)
        if not state:
            return None

        cleaned_q = question.strip()
        if not cleaned_q:
            return None
        await self.broadcast(
            state,
            {
                "event": "followup.requested",
                "session_id": state.session_id,
                "question": cleaned_q,
                "timestamp": utc_now_iso(),
            },
        )

        llm, _ = self._providers_for(state.mode)
        transcript_texts = [seg.text for seg in state.transcript]
        cards = list(state.cards.values())

        try:
            answer, evidence_status = await llm.answer_followup(
                cleaned_q, transcript_texts, cards
            )
        except Exception as exc:
            await self.broadcast(
                state,
                {
                    "event": "provider.error",
                    "session_id": state.session_id,
                    "provider": "llm",
                    "message": str(exc),
                    "timestamp": utc_now_iso(),
                },
            )
            return None

        entry = FollowUpEntry(
            question=cleaned_q,
            answer=answer,
            evidence_status=evidence_status,  # type: ignore[arg-type]
        )
        state.followups.append(entry)

        await self.broadcast(
            state,
            {
                "event": "followup.answered",
                "session_id": state.session_id,
                "question": entry.question,
                "answer": entry.answer,
                "evidence_status": entry.evidence_status,
                "timestamp": entry.timestamp,
            },
        )
        return entry

    async def start_demo_playback(self, session_id: str) -> bool:
        state = self._sessions.get(session_id)
        if not state or not state.active:
            return False
        if state.demo_task and not state.demo_task.done():
            return True

        async def _play() -> None:
            for step in DEMO_LECTURE_STEPS:
                if not state.active:
                    break
                await asyncio.sleep(step["delay"])
                if not state.active:
                    break
                await self.handle_partial_transcript(
                    session_id, step["segment_id"], step["partial"]
                )
                await asyncio.sleep(0.35)
                if not state.active:
                    break
                await self.handle_final_transcript(
                    session_id, step["segment_id"], step["final"]
                )

        state.demo_task = asyncio.create_task(_play())
        return True

    async def end_session(self, session_id: str) -> dict | None:
        state = self._sessions.get(session_id)
        if not state:
            return None
        state.active = False
        if state.demo_task and not state.demo_task.done():
            state.demo_task.cancel()
        for task in list(state.background_tasks):
            if not task.done():
                task.cancel()
        state.background_tasks.clear()

        duration_seconds = (
            max(0, int(time.monotonic() - state.started_monotonic))
            if state.started_monotonic
            else 0
        )
        cards = list(state.cards.values())
        relationships = sorted(
            {rel for c in cards for rel in c.related_concepts if rel}
        )
        key_examples = [c.examples[0] for c in cards if c.examples]
        further_learning = [
            c.topic for c in cards if c.evidence_status == "no_sources"
        ]

        summary = {
            "title": state.title,
            "topic": state.current_topic or state.title,
            "duration_seconds": duration_seconds,
            "total_segments": len(state.transcript),
            "total_cards": len(cards),
            "concepts": [c.topic for c in cards],
            "relationships": relationships,
            "key_examples": key_examples,
            "questions_asked": [f.question for f in state.followups],
            "further_learning": further_learning,
        }
        await self.broadcast(
            state,
            {
                "event": "session.ended",
                "session_id": state.session_id,
                "summary": summary,
                "timestamp": utc_now_iso(),
            },
        )
        return summary
