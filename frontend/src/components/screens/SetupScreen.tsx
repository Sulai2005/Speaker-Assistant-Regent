"use client";

import { useState } from "react";
import type { ProviderStatusMap, SessionMode } from "@/types/session";

interface SetupScreenProps {
  title: string;
  onTitleChange: (title: string) => void;
  selectedMode: SessionMode;
  onModeChange: (mode: SessionMode) => void;
  language: string;
  onLanguageChange: (lang: string) => void;
  speechSupported: boolean;
  providerStatus: ProviderStatusMap | null;
  onLaunchLive: () => void;
  onLaunchDemo: () => void;
  onBack: () => void;
}

export function SetupScreen({
  title,
  onTitleChange,
  selectedMode,
  onModeChange,
  language,
  onLanguageChange,
  speechSupported,
  providerStatus,
  onLaunchLive,
  onLaunchDemo,
  onBack,
}: SetupScreenProps) {
  const [consented, setConsented] = useState(false);
  const llmMissing = providerStatus?.providers.llm.status !== "configured";

  const canStart = selectedMode === "demo" || (consented && speechSupported);

  const handleStart = () => {
    if (selectedMode === "demo") {
      onLaunchDemo();
    } else {
      onLaunchLive();
    }
  };

  return (
    <main className="mx-auto flex w-full max-w-2xl flex-1 flex-col justify-center px-6 py-10">
      <div className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-8">
        <p className="mb-2 text-xs font-semibold tracking-wider uppercase text-[var(--ink-muted)]">
          Session Setup
        </p>
        <h2 className="mb-6 text-xl font-semibold text-[var(--ink-primary)]">
          Configure session, language &amp; consent
        </h2>

        <div className="mb-5">
          <label
            htmlFor="setup-title"
            className="mb-2 block text-xs font-semibold uppercase tracking-wide text-[var(--ink-primary)]"
          >
            Session Title
          </label>
          <input
            id="setup-title"
            type="text"
            value={title}
            onChange={(e) => onTitleChange(e.target.value)}
            placeholder="e.g., CS401 — AI & RAG Lecture"
            className="w-full border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-3 py-2 text-sm text-[var(--ink-primary)] focus:border-[var(--border-active)] focus:outline-none"
          />
        </div>

        <div className="mb-5 grid grid-cols-2 gap-3">
          <button
            type="button"
            onClick={() => onModeChange("demo")}
            className={`border p-3 text-left text-xs transition ${
              selectedMode === "demo"
                ? "border-[var(--border-active)] bg-[var(--bg-surface)] font-semibold text-[var(--ink-primary)]"
                : "border-[var(--border-hairline)] text-[var(--ink-secondary)]"
            }`}
          >
            Demo Mode (Zero Keys)
            <span className="mt-1 block font-normal text-[var(--ink-muted)]">
              Scripted lecture &amp; local cards
            </span>
          </button>
          <button
            type="button"
            onClick={() => onModeChange("live")}
            className={`border p-3 text-left text-xs transition ${
              selectedMode === "live"
                ? "border-[var(--border-active)] bg-[var(--bg-surface)] font-semibold text-[var(--ink-primary)]"
                : "border-[var(--border-hairline)] text-[var(--ink-secondary)]"
            }`}
          >
            Live Mic Mode
            <span className="mt-1 block font-normal text-[var(--ink-muted)]">
              Web Speech + Gemini + Search
            </span>
          </button>
        </div>

        {selectedMode === "live" && !speechSupported && (
          <div className="mb-5 border border-[var(--border-active)] bg-[var(--bg-surface)] p-4 text-xs text-[var(--ink-primary)]">
            <strong>Browser speech recognition unavailable.</strong> Web Speech API works in
            Chrome and Edge. Switch to Demo Mode above to run with zero setup.
          </div>
        )}

        {selectedMode === "live" && llmMissing && (
          <div className="mb-5 border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-4 text-xs text-[var(--ink-secondary)]">
            <strong>Note:</strong> Backend <code>GEMINI_API_KEY</code> is currently{" "}
            <em>key not set</em>. Live Mode will report transparent provider errors instead of
            faking AI responses.
          </div>
        )}

        <div className="mb-6">
          <label
            htmlFor="setup-lang"
            className="mb-2 block text-xs font-semibold uppercase tracking-wide text-[var(--ink-primary)]"
          >
            Spoken Language
          </label>
          <select
            id="setup-lang"
            value={language}
            onChange={(e) => onLanguageChange(e.target.value)}
            className="w-full border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-3 py-2 text-sm text-[var(--ink-primary)] focus:border-[var(--border-active)] focus:outline-none"
          >
            <option value="en-IN">English (India) — en-IN</option>
            <option value="hi-IN">Hindi — hi-IN</option>
            <option value="ta-IN">Tamil — ta-IN</option>
          </select>
        </div>

        {selectedMode === "live" && (
          <label className="mb-6 flex cursor-pointer items-start gap-3 border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-4 text-xs leading-relaxed text-[var(--ink-secondary)]">
            <input
              type="checkbox"
              checked={consented}
              onChange={(e) => setConsented(e.target.checked)}
              className="mt-0.5 h-4 w-4 accent-[var(--ink-primary)]"
            />
            <span>
              I confirm I have classroom/speaker consent to transcribe audio in real time. Audio is
              processed by the browser speech-recognition service and transcript text is sent to
              configured backend providers for this session only.
            </span>
          </label>
        )}

        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={onBack}
            className="border border-[var(--border-hairline)] px-4 py-2 text-xs font-medium text-[var(--ink-secondary)] hover:border-[var(--border-active)]"
          >
            Back
          </button>
          <button
            type="button"
            disabled={!canStart}
            onClick={handleStart}
            className="bg-[var(--ink-primary)] px-5 py-2 text-xs font-medium text-white transition hover:opacity-85 disabled:opacity-40"
          >
            {selectedMode === "demo" ? "Start Demo Session" : "Enter Live Session"}
          </button>
        </div>
      </div>
    </main>
  );
}
