import asyncio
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
    TranscriptSegment,
    utc_now_iso,
)


@dataclass
class SessionState:
    session_id: str
    mode: SessionMode
    language: str
    active: bool = True
    created_at: str = field(default_factory=utc_now_iso)
    transcript: list[TranscriptSegment] = field(default_factory=list)
    seen_segment_ids: set[str] = field(default_factory=set)
    seen_concept_ids: set[str] = field(default_factory=set)
    cards: dict[str, KnowledgeCard] = field(default_factory=dict)
    followups: list[FollowUpEntry] = field(default_factory=list)
    connections: list[WebSocket] = field(default_factory=list)
    background_tasks: set[asyncio.Task] = field(default_factory=set)
    demo_task: asyncio.Task | None = None

    def to_snapshot(self) -> SessionSnapshot:
        return SessionSnapshot(
            session_id=self.session_id,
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

    def __init__(self, llm: LLMProvider, search: SearchProvider) -> None:
        self._llm = llm
        self._search = search
        self._sessions: dict[str, SessionState] = {}

    def create_session(self, mode: SessionMode = "demo", language: str = "en-IN") -> SessionState:
        session_id = f"{mode}-{uuid.uuid4().hex[:8]}"
        state = SessionState(session_id=session_id, mode=mode, language=language)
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

        recent_context = [seg.text for seg in state.transcript[-5:]]
        concept = await self._llm.detect_concept(
            cleaned, recent_context, state.seen_concept_ids
        )
        if concept is None:
            return None

        state.seen_concept_ids.add(concept.concept_id)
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

        # Spawn non-blocking background research so transcript delivery never stalls
        task = asyncio.create_task(self._run_research_and_card(state, concept))
        state.background_tasks.add(task)
        task.add_done_callback(state.background_tasks.discard)
        return concept

    async def _run_research_and_card(
        self, state: SessionState, concept: DetectedConcept
    ) -> None:
        request_id = f"req-{uuid.uuid4().hex[:8]}"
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

        try:
            sources = await self._search.search(concept.query)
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

        card = await self._llm.build_card(concept, sources)
        state.cards[card.concept_id] = card

        await self.broadcast(
            state,
            {
                "event": "knowledge_card.updated",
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
        await self.broadcast(
            state,
            {
                "event": "followup.received",
                "session_id": state.session_id,
                "question": cleaned_q,
                "timestamp": utc_now_iso(),
            },
        )

        transcript_texts = [seg.text for seg in state.transcript]
        cards = list(state.cards.values())
        answer, evidence_status = await self._llm.answer_followup(
            cleaned_q, transcript_texts, cards
        )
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

        summary = {
            "total_segments": len(state.transcript),
            "total_cards": len(state.cards),
            "concepts": [c.topic for c in state.cards.values()],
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
