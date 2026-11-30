"use client";

import type { MicTarget } from "@/hooks/useSpeechRecognition";
import type { SessionMode, TranscriptSegment } from "@/types/session";

interface TranscriptPanelProps {
  mode: SessionMode;
  language: string;
  currentTopic: string;
  elapsedSeconds: number;
  transcript: TranscriptSegment[];
  partialText: string;
  demoRunning: boolean;
  micTarget: MicTarget;
  reconnecting: boolean;
  speechSupported: boolean;
  onStartDemo: () => void;
  onStartMic: () => void;
  onStopMic: () => void;
}

function formatDuration(totalSeconds: number): string {
  const mins = Math.floor(totalSeconds / 60)
    .toString()
    .padStart(2, "0");
  const secs = (totalSeconds % 60).toString().padStart(2, "0");
  return `${mins}:${secs}`;
}

export function TranscriptPanel({
  mode,
  language,
  currentTopic,
  elapsedSeconds,
  transcript,
  partialText,
  demoRunning,
  micTarget,
  reconnecting,
  speechSupported,
  onStartDemo,
  onStartMic,
  onStopMic,
}: TranscriptPanelProps) {
  const isListening = micTarget === "lecture";

  return (
    <section className="flex h-full flex-col border-r border-[var(--border-hairline)] bg-[var(--bg-primary)]">
      <div className="flex items-center justify-between border-b border-[var(--border-hairline)] px-4 py-3.5">
        <div>
          <div className="flex items-center gap-2">
            <span
              className={`inline-block h-2 w-2 rounded-full ${
                isListening || demoRunning
                  ? "animate-pulse bg-[var(--ink-primary)]"
                  : "border border-[var(--ink-muted)]"
              }`}
            />
            <h2 className="text-xs font-semibold tracking-wider uppercase text-[var(--ink-primary)]">
              Lecture Monitor
            </h2>
          </div>
          <p className="mt-0.5 text-[11px] text-[var(--ink-muted)]">
            {formatDuration(elapsedSeconds)} · {language} ·{" "}
            {mode === "live"
              ? reconnecting
                ? "Reconnecting mic..."
                : isListening
                ? "Listening"
                : micTarget === "followup"
                ? "Follow-up mic"
                : "Paused"
              : demoRunning
              ? "Demo streaming"
              : "Idle"}
          </p>
        </div>

        {mode === "demo" ? (
          <button
            type="button"
            onClick={onStartDemo}
            className="bg-[var(--ink-primary)] px-3 py-1.5 text-xs font-medium text-white transition hover:opacity-85"
          >
            {demoRunning ? "Restart" : "Start Demo"}
          </button>
        ) : isListening ? (
          <button
            type="button"
            onClick={onStopMic}
            className="border border-[var(--border-active)] bg-[var(--bg-primary)] px-3 py-1.5 text-xs font-medium text-[var(--ink-primary)] transition hover:bg-[var(--bg-subtle)]"
          >
            Pause Mic
          </button>
        ) : (
          <button
            type="button"
            disabled={!speechSupported}
            onClick={onStartMic}
            className="bg-[var(--ink-primary)] px-3 py-1.5 text-xs font-medium text-white transition hover:opacity-85 disabled:opacity-40"
          >
            Start Mic
          </button>
        )}
      </div>

      {currentTopic && (
        <div className="border-b border-[var(--border-hairline)] bg-[var(--bg-surface)] px-4 py-2 text-xs">
          <span className="text-[var(--ink-muted)]">Topic: </span>
          <span className="font-semibold text-[var(--ink-primary)]">{currentTopic}</span>
        </div>
      )}

      <div className="flex-1 space-y-2.5 overflow-y-auto p-4">
        {transcript.length === 0 && !partialText && (
          <div className="border border-dashed border-[var(--border-hairline)] bg-[var(--bg-surface)] p-3.5 text-xs leading-relaxed text-[var(--ink-secondary)]">
            {mode === "demo"
              ? "Demo Mode active. Click Start Demo to stream scripted lecture segments."
              : "Microphone is ready. Speak naturally as a lecturer — finalized phrases trigger automatic concept detection."}
          </div>
        )}

        {transcript.map((seg) => (
          <div
            key={seg.segment_id}
            className="border-l-2 border-[var(--ink-primary)] pl-2.5 text-xs leading-relaxed text-[var(--ink-primary)]"
          >
            <span className="mb-0.5 block font-mono text-[10px] text-[var(--ink-muted)]">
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
          <div className="border-l-2 border-[var(--border-hairline)] pl-2.5 text-xs italic text-[var(--ink-secondary)]">
            {partialText}...
          </div>
        )}
      </div>
    </section>
  );
}
