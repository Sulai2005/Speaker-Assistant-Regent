"use client";

import { FormEvent, useState } from "react";
import type { MicTarget } from "@/hooks/useSpeechRecognition";
import type { FollowUpEntry } from "@/types/session";

interface AssistantPanelProps {
  followups: FollowUpEntry[];
  micTarget: MicTarget;
  speechSupported: boolean;
  onAsk: (question: string) => Promise<void>;
  onStartVoiceFollowUp: () => void;
}

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const SUGGESTED_QUESTIONS = [
  "Explain the difference between embeddings and vector databases",
  "Explain this in Tamil with a simple example",
];

export function AssistantPanel({
  followups,
  micTarget,
  speechSupported,
  onAsk,
  onStartVoiceFollowUp,
}: AssistantPanelProps) {
  const [input, setInput] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [speakingIdx, setSpeakingIdx] = useState<number | null>(null);

  const handleSpeak = async (text: string, idx: number) => {
    setSpeakingIdx(idx);
    try {
      const res = await fetch(`${API_URL}/api/tts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      if (res.ok) {
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const audio = new Audio(url);
        audio.onended = () => {
          URL.revokeObjectURL(url);
          setSpeakingIdx(null);
        };
        await audio.play();
        return;
      }
    } catch {
      // Fallback to browser speechSynthesis
    }
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      const utt = new SpeechSynthesisUtterance(text);
      utt.onend = () => setSpeakingIdx(null);
      window.speechSynthesis.speak(utt);
    } else {
      setSpeakingIdx(null);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!input.trim() || submitting) return;
    setSubmitting(true);
    try {
      await onAsk(input);
      setInput("");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="flex h-full flex-col bg-[var(--bg-primary)]">
      <div className="flex items-center justify-between border-b border-[var(--border-hairline)] px-5 py-3.5">
        <div>
          <h2 className="text-xs font-semibold tracking-wider uppercase text-[var(--ink-primary)]">
            Follow-up Assistant
          </h2>
          <p className="text-xs text-[var(--ink-muted)]">
            Ask by text or voice without interrupting
          </p>
        </div>

        <button
          type="button"
          disabled={!speechSupported || micTarget === "followup"}
          onClick={onStartVoiceFollowUp}
          className="border border-[var(--border-active)] bg-[var(--bg-primary)] px-3 py-1.5 text-xs font-medium text-[var(--ink-primary)] transition hover:bg-[var(--bg-subtle)] disabled:opacity-40"
        >
          {micTarget === "followup" ? "Listening..." : "Ask by Voice"}
        </button>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto p-5">
        {followups.length === 0 && (
          <div className="space-y-2">
            <p className="text-xs text-[var(--ink-muted)]">Try a contextual question:</p>
            {SUGGESTED_QUESTIONS.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => onAsk(q)}
                className="block w-full border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-2.5 text-left text-xs text-[var(--ink-primary)] transition hover:border-[var(--border-active)]"
              >
                &ldquo;{q}&rdquo;
              </button>
            ))}
          </div>
        )}

        {followups.map((item, idx) => (
          <div key={idx} className="space-y-2 border-b border-[var(--border-hairline)] pb-3">
            <div className="text-xs font-semibold text-[var(--ink-primary)]">
              Q: {item.question}
            </div>
            <div className="bg-[var(--bg-surface)] p-3 text-xs leading-relaxed text-[var(--ink-secondary)]">
              {item.answer}
              <div className="mt-2 flex items-center justify-between">
                <span className="text-[10px] uppercase tracking-wider text-[var(--ink-muted)]">
                  Evidence: {item.evidence_status}
                </span>
                <button
                  type="button"
                  onClick={() => handleSpeak(item.answer, idx)}
                  className="text-[11px] underline text-[var(--ink-secondary)] hover:text-[var(--ink-primary)]"
                >
                  {speakingIdx === idx ? "Speaking..." : "Listen"}
                </button>
              </div>
            </div>
          </div>
        ))}
        {submitting && (
          <div className="border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-3 text-xs text-[var(--ink-secondary)]">
            Generating contextual answer...
          </div>
        )}
      </div>

      <form
        onSubmit={handleSubmit}
        className="flex gap-2 border-t border-[var(--border-hairline)] p-4"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask a follow-up question..."
          className="flex-1 border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-3 py-2 text-xs text-[var(--ink-primary)] placeholder:text-[var(--ink-muted)] focus:border-[var(--border-active)] focus:outline-none"
        />
        <button
          type="submit"
          disabled={submitting || !input.trim()}
          className="bg-[var(--ink-primary)] px-4 py-2 text-xs font-medium text-white transition hover:opacity-85 disabled:opacity-40"
        >
          {submitting ? "..." : "Ask"}
        </button>
      </form>
    </section>
  );
}
