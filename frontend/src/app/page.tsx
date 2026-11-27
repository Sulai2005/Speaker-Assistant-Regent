"use client";

import { AssistantPanel } from "@/components/assistant/AssistantPanel";
import { KnowledgePanel } from "@/components/knowledge/KnowledgePanel";
import { TopBar } from "@/components/layout/TopBar";
import { TranscriptPanel } from "@/components/transcript/TranscriptPanel";
import { useSessionSocket } from "@/hooks/useSessionSocket";

export default function HomePage() {
  const {
    connected,
    active,
    demoRunning,
    language,
    setLanguage,
    partialText,
    transcript,
    cards,
    researchingTopics,
    followups,
    providerStatus,
    summary,
    error,
    startDemo,
    askFollowUp,
    endSession,
  } = useSessionSocket();

  return (
    <div className="flex h-screen flex-col bg-[var(--bg-primary)]">
      <TopBar
        connected={connected}
        active={active}
        language={language}
        onLanguageChange={setLanguage}
        onEndSession={endSession}
      />

      {error && (
        <div className="border-b border-[var(--border-active)] bg-[var(--bg-surface)] px-6 py-2 text-xs text-[var(--ink-primary)]">
          {error}
        </div>
      )}

      {summary && (
        <div className="border-b border-[var(--border-hairline)] bg-[var(--bg-surface)] px-6 py-3 text-xs text-[var(--ink-primary)]">
          <strong>Session Ended</strong> — {summary.total_segments} transcript segments,{" "}
          {summary.total_cards} knowledge cards ({summary.concepts.join(", ") || "none"}).
        </div>
      )}

      <main className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-3">
        <TranscriptPanel
          transcript={transcript}
          partialText={partialText}
          demoRunning={demoRunning}
          onStartDemo={startDemo}
        />
        <KnowledgePanel cards={cards} researchingTopics={researchingTopics} />
        <AssistantPanel followups={followups} onAsk={askFollowUp} />
      </main>

      <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-[var(--border-hairline)] bg-[var(--bg-primary)] px-6 py-2.5 text-[11px] text-[var(--ink-muted)]">
        <span>Consent-based session · In-memory state only</span>
        <span>
          LLM: {providerStatus?.providers.llm.status ?? "key not set"} · Search:{" "}
          {providerStatus?.providers.search.status ?? "key not set"} (Wikipedia fallback)
        </span>
      </footer>
    </div>
  );
}
