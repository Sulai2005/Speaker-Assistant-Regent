from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


EvidenceStatus = Literal["demo", "source_backed", "partial", "no_sources"]
CardStatus = Literal["researching", "ready", "error"]
SessionMode = Literal["demo", "live"]


class TranscriptSegment(BaseModel):
    segment_id: str
    text: str
    is_final: bool = True
    timestamp: str = Field(default_factory=utc_now_iso)


class SourceReference(BaseModel):
    title: str
    url: str
    snippet: str = ""
    provider: str = "demo"


class KnowledgeCard(BaseModel):
    concept_id: str
    topic: str
    trigger: str
    explanation: str
    examples: list[str] = Field(default_factory=list)
    why_it_matters: list[str] = Field(default_factory=list)
    technical_details: str = ""
    related_concepts: list[str] = Field(default_factory=list)
    sources: list[SourceReference] = Field(default_factory=list)
    evidence_status: EvidenceStatus = "demo"
    status: CardStatus = "ready"


class FollowUpEntry(BaseModel):
    question: str
    answer: str
    evidence_status: EvidenceStatus = "demo"
    timestamp: str = Field(default_factory=utc_now_iso)


class CreateSessionRequest(BaseModel):
    mode: SessionMode = "live"
    language: str = "en-IN"
    title: str = "Live Lecture Session"


class FollowUpRequest(BaseModel):
    question: str


class SessionSnapshot(BaseModel):
    session_id: str
    title: str = "Live Lecture Session"
    current_topic: str = ""
    mode: SessionMode
    language: str
    active: bool
    transcript: list[TranscriptSegment] = Field(default_factory=list)
    cards: list[KnowledgeCard] = Field(default_factory=list)
    followups: list[FollowUpEntry] = Field(default_factory=list)
    created_at: str = Field(default_factory=utc_now_iso)
