"use client";

import type { KnowledgeCard } from "@/types/session";

interface KnowledgePanelProps {
  cards: KnowledgeCard[];
  researchingTopics: string[];
}

export function KnowledgePanel({ cards, researchingTopics }: KnowledgePanelProps) {
  return (
    <section className="flex h-full flex-col border-r border-[var(--border-hairline)] bg-[var(--bg-surface)]">
      <div className="flex items-center justify-between border-b border-[var(--border-hairline)] bg-[var(--bg-primary)] px-6 py-3.5">
        <div>
          <h2 className="text-xs font-semibold tracking-wider uppercase text-[var(--ink-primary)]">
            Intelligence Feed
          </h2>
          <p className="text-xs text-[var(--ink-muted)]">
            Automatic concept detection &amp; sourced explanations ({cards.length})
          </p>
        </div>
        {researchingTopics.length > 0 && (
          <span className="border border-[var(--border-active)] px-2.5 py-0.5 text-[11px] font-medium text-[var(--ink-primary)]">
            Researching...
          </span>
        )}
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto p-6">
        {researchingTopics.map((topic) => (
          <div
            key={topic}
            className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-4 text-xs text-[var(--ink-secondary)]"
          >
            Detecting &amp; researching <strong>{topic}</strong> in background...
          </div>
        ))}

        {cards.length === 0 && researchingTopics.length === 0 && (
          <div className="border border-dashed border-[var(--border-hairline)] bg-[var(--bg-primary)] p-6 text-xs leading-relaxed text-[var(--ink-secondary)]">
            As the lecture progresses, Regent automatically identifies technical concepts,
            researches supporting educational sources, and displays structured knowledge cards here.
          </div>
        )}

        {cards.map((card) => (
          <article
            key={card.concept_id}
            className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-5"
          >
            <div className="mb-2 flex items-start justify-between gap-2">
              <h3 className="text-base font-semibold text-[var(--ink-primary)]">
                {card.topic}
              </h3>
              <span className="shrink-0 border border-[var(--border-hairline)] bg-[var(--bg-surface)] px-2 py-0.5 text-[11px] font-medium uppercase tracking-wide text-[var(--ink-secondary)]">
                {card.evidence_status}
              </span>
            </div>

            <p className="mb-3 text-xs text-[var(--ink-muted)]">{card.trigger}</p>
            <p className="mb-3 text-sm leading-relaxed text-[var(--ink-primary)]">
              {card.explanation}
            </p>

            {card.examples.length > 0 && (
              <div className="mb-3 border-l-2 border-[var(--border-hairline)] bg-[var(--bg-surface)] p-3 text-xs leading-relaxed text-[var(--ink-secondary)]">
                <span className="mb-1 block font-semibold uppercase tracking-wide text-[var(--ink-primary)]">
                  Real-World Example
                </span>
                {card.examples[0]}
              </div>
            )}

            {card.why_it_matters.length > 0 && (
              <ul className="mb-3 list-disc space-y-1 pl-4 text-xs text-[var(--ink-secondary)]">
                {card.why_it_matters.map((point, idx) => (
                  <li key={idx}>{point}</li>
                ))}
              </ul>
            )}

            {card.technical_details && (
              <p className="mb-3 text-xs text-[var(--ink-muted)]">
                <strong>Technical detail:</strong> {card.technical_details}
              </p>
            )}

            {card.related_concepts && card.related_concepts.length > 0 && (
              <div className="mb-3 flex flex-wrap gap-1.5">
                {card.related_concepts.map((rel) => (
                  <span
                    key={rel}
                    className="border border-[var(--border-hairline)] bg-[var(--bg-surface)] px-2 py-0.5 text-[11px] text-[var(--ink-secondary)]"
                  >
                    {rel}
                  </span>
                ))}
              </div>
            )}

            {card.sources.length > 0 && (
              <div className="border-t border-[var(--border-hairline)] pt-2.5 text-xs">
                <span className="font-medium text-[var(--ink-muted)]">Sources: </span>
                {card.sources.map((src, idx) => (
                  <a
                    key={idx}
                    href={src.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mr-3 underline decoration-[var(--border-hairline)] underline-offset-2 hover:text-[var(--ink-primary)]"
                  >
                    {src.title}
                  </a>
                ))}
              </div>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
