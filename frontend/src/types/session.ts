export type EvidenceStatus = "demo" | "source_backed" | "partial" | "no_sources";
export type CardStatus = "researching" | "ready" | "error";
export type SessionMode = "demo" | "live";
export type ScreenName = "welcome" | "setup" | "live" | "summary" | "settings";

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
  provider?: string;
}

export interface KnowledgeCard {
  concept_id: string;
  topic: string;
  trigger: string;
  explanation: string;
  examples: string[];
  why_it_matters: string[];
  technical_details?: string;
  related_concepts?: string[];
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
  active_llm_provider?: "auto" | "openrouter" | "gemini";
  openrouter_model?: string;
  gemini_model?: string;
  providers: {
    stt: { name: string; status: string };
    llm: { name: string; status: string };
    openrouter?: { name: string; status: string };
    gemini?: { name: string; status: string };
    search: { name: string; status: string; fallback?: string };
  };
}

export interface SessionSummary {
  title?: string;
  topic?: string;
  duration_seconds?: number;
  total_segments: number;
  total_cards: number;
  concepts: string[];
  relationships?: string[];
  key_examples?: string[];
  questions_asked?: string[];
  further_learning?: string[];
}
