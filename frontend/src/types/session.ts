export type EvidenceStatus = "demo" | "verified" | "partial" | "unverified";
export type CardStatus = "researching" | "ready" | "error";

export interface TranscriptSegment {
  segment_id: string;
  text: string;
  is_final: boolean;
  timestamp: string;
}

export interface SourceReference {
  title: string;
  url: string;
  snippet: string;
}

export interface KnowledgeCard {
  concept_id: string;
  topic: string;
  trigger: string;
  explanation: string;
  examples: string[];
  why_it_matters: string[];
  sources: SourceReference[];
  evidence_status: EvidenceStatus;
  status: CardStatus;
}

export interface FollowUpEntry {
  question: string;
  answer: string;
  evidence_status: EvidenceStatus;
  timestamp: string;
}

export interface ProviderStatusMap {
  demo_mode: boolean;
  providers: {
    stt: { name: string; status: string };
    llm: { name: string; status: string };
    search: { name: string; status: string; fallback?: string };
  };
}

export interface SessionSummary {
  total_segments: number;
  total_cards: number;
  concepts: string[];
}
