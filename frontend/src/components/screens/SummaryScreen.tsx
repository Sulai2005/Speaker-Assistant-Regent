"use client";

import type { FollowUpEntry, KnowledgeCard, SessionSummary } from "@/types/session";

interface SummaryScreenProps {
  summary: SessionSummary | null;
  cards: KnowledgeCard[];
  followups: FollowUpEntry[];
  onNewSession: () => void;
}

export function SummaryScreen({
  summary,
  cards,
  followups,
  onNewSession,
}: SummaryScreenProps) {
  const duration = summary?.duration_seconds ?? 0;
  const relationships = summary?.relationships ?? [];
  const furtherLearning = summary?.further_learning ?? [];

  return (
    <main className="mx-auto w-full max-w-4xl flex-1 px-6 py-10">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-4 border-b border-[var(--border-hairline)] pb-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-[var(--ink-muted)]">
            Session Summary {summary?.title ? `· ${summary.title}` : ""}
          </p>
          <h2 className="text-2xl font-semibold text-[var(--ink-primary)]">
            {summary?.topic && summary.topic !== summary.title ? `${summary.topic} — ` : ""}
            {cards.length} {cards.length === 1 ? "concept" : "concepts"} ·{" "}
            {summary?.total_segments ?? 0} segments · {duration}s
          </h2>
        </div>
        <button
          type="button"
          onClick={onNewSession}
          className="bg-[var(--ink-primary)] px-4 py-2 text-xs font-medium text-white hover:opacity-85"
        >
          Start New Session
        </button>
      </div>

      <div className="space-y-4">
        {cards.length === 0 ? (
          <div className="border border-dashed border-[var(--border-hairline)] p-6 text-xs text-[var(--ink-secondary)]">
            No meaningful lecture concepts were detected during this session.
          </div>
        ) : (
          cards.map((card) => (
            <article
              key={card.concept_id}
              className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-5"
            >
              <div className="mb-2 flex items-center justify-between">
                <h3 className="text-base font-semibold text-[var(--ink-primary)]">{card.topic}</h3>
                <span className="border border-[var(--border-hairline)] bg-[var(--bg-surface)] px-2 py-0.5 text-[11px] uppercase text-[var(--ink-secondary)]">
                  {card.evidence_status}
                </span>
              </div>
              <p className="mb-3 text-sm text-[var(--ink-secondary)]">{card.explanation}</p>
              {card.examples.length > 0 && (
                <p className="mb-2 text-xs text-[var(--ink-muted)]">
                  <strong>Example:</strong> {card.examples[0]}
                </p>
              )}
              {card.why_it_matters.length > 0 && (
                <ul className="mb-3 list-disc space-y-1 pl-4 text-xs text-[var(--ink-secondary)]">
                  {card.why_it_matters.map((pt, i) => (
                    <li key={i}>{pt}</li>
                  ))}
                </ul>
              )}
              {card.sources.length > 0 && (
                <div className="text-xs text-[var(--ink-muted)]">
                  Sources:{" "}
                  {card.sources.map((s, idx) => (
                    <a
                      key={idx}
                      href={s.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="mr-3 underline"
                    >
                      {s.title}
                    </a>
                  ))}
                </div>
              )}
            </article>
          ))
        )}

        {relationships.length > 0 && (
          <section className="border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-4">
            <h3 className="mb-2 text-xs font-semibold uppercase tracking-wider text-[var(--ink-primary)]">
              Related Concepts &amp; Connections
            </h3>
            <div className="flex flex-wrap gap-1.5">
              {relationships.map((rel) => (
                <span
                  key={rel}
                  className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-2.5 py-1 text-xs text-[var(--ink-secondary)]"
                >
                  {rel}
                </span>
              ))}
            </div>
          </section>
        )}

        {furtherLearning.length > 0 && (
          <section className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-4 text-xs">
            <h3 className="mb-1 font-semibold uppercase tracking-wider text-[var(--ink-primary)]">
              Needs Further Verification
            </h3>
            <p className="text-[var(--ink-secondary)]">{furtherLearning.join(", ")}</p>
          </section>
        )}

        {followups.length > 0 && (
          <section className="mt-8 border-t border-[var(--border-hairline)] pt-6">
            <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-[var(--ink-primary)]">
              Follow-up Questions ({followups.length})
            </h3>
            <div className="space-y-3">
              {followups.map((f, idx) => (
                <div key={idx} className="border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-4 text-xs">
                  <p className="font-semibold text-[var(--ink-primary)]">Q: {f.question}</p>
                  <p className="mt-1 text-[var(--ink-secondary)]">{f.answer}</p>
                </div>
              ))}
            </div>
          </section>
        )}
      </div>
    </main>
  );
}
