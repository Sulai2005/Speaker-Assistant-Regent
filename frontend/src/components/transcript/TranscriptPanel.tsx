"use client";

import type { TranscriptSegment } from "@/types/session";

interface TranscriptPanelProps {
  transcript: TranscriptSegment[];
  partialText: string;
  demoRunning: boolean;
  onStartDemo: () => void;
}

export function TranscriptPanel({
  transcript,
  partialText,
  demoRunning,
  onStartDemo,
}: TranscriptPanelProps) {
  return (
    <section className="flex h-full flex-col border-r border-[var(--border-hairline)] bg-[var(--bg-primary)]">
      <div className="flex items-center justify-between border-b border-[var(--border-hairline)] px-5 py-3.5">
        <div>
          <h2 className="text-xs font-semibold tracking-wider uppercase text-[var(--ink-primary)]">
            Live Conversation
          </h2>
          <p className="text-xs text-[var(--ink-muted)]">
            {demoRunning ? "Listening to demo lecture..." : "Ready to start"}
          </p>
        </div>

        <button
          type="button"
          onClick={onStartDemo}
          className="bg-[var(--ink-primary)] px-3.5 py-1.5 text-xs font-medium text-white transition hover:opacity-85"
        >
          {demoRunning ? "Restart Demo" : "Start Demo Lecture"}
        </button>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto p-5">
        {transcript.length === 0 && !partialText && (
          <div className="border border-dashed border-[var(--border-hairline)] bg-[var(--bg-surface)] p-4 text-xs leading-relaxed text-[var(--ink-secondary)]">
            Click <strong>Start Demo Lecture</strong> to stream a sample AI &amp; RAG lecture
            through the unified event pipeline without any API keys.
          </div>
        )}

        {transcript.map((seg) => (
          <div
            key={seg.segment_id}
            className="border-l-2 border-[var(--ink-primary)] pl-3 text-sm leading-relaxed text-[var(--ink-primary)]"
          >
            <span className="mb-0.5 block font-mono text-[11px] text-[var(--ink-muted)]">
              {new Date(seg.timestamp).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit",
              })}
            </span>
            {seg.text}
          </div>
        ))}

        {partialText && (
          <div className="border-l-2 border-[var(--border-hairline)] pl-3 text-sm italic text-[var(--ink-secondary)]">
            {partialText}...
          </div>
        )}
      </div>
    </section>
  );
}
