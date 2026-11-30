"use client";

interface WelcomeScreenProps {
  onStartDemo: () => void;
  onStartLiveSetup: () => void;
  onOpenSettings: () => void;
}

export function WelcomeScreen({
  onStartDemo,
  onStartLiveSetup,
  onOpenSettings,
}: WelcomeScreenProps) {
  return (
    <main className="mx-auto flex w-full max-w-3xl flex-1 flex-col justify-center px-6 py-12">
      <div className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-8 sm:p-10">
        <p className="mb-3 text-xs font-semibold tracking-[0.18em] uppercase text-[var(--ink-muted)]">
          Inclusive Education · Live Lecture Intelligence
        </p>
        <h1 className="mb-4 text-3xl font-semibold tracking-tight text-[var(--ink-primary)] sm:text-4xl">
          Speak naturally. Regent turns live lectures into sourced knowledge.
        </h1>
        <p className="mb-8 max-w-2xl text-sm leading-relaxed text-[var(--ink-secondary)]">
          Speaker Assistant | Regent captures your live microphone speech with consent, tracks
          the lecture topic, detects unfamiliar technical concepts automatically, and surfaces
          researched knowledge cards while you keep teaching or listening.
        </p>

        <div className="flex flex-wrap items-center gap-3">
          <button
            type="button"
            onClick={onStartLiveSetup}
            className="bg-[var(--ink-primary)] px-5 py-2.5 text-xs font-medium text-white transition hover:opacity-85"
          >
            Start Live Mic Session
          </button>
          <button
            type="button"
            onClick={onStartDemo}
            className="border border-[var(--border-active)] bg-[var(--bg-primary)] px-5 py-2.5 text-xs font-medium text-[var(--ink-primary)] transition hover:bg-[var(--bg-subtle)]"
          >
            Demo Mode (Zero Keys)
          </button>
          <button
            type="button"
            onClick={onOpenSettings}
            className="px-3 py-2.5 text-xs font-medium text-[var(--ink-secondary)] underline underline-offset-4 hover:text-[var(--ink-primary)]"
          >
            Provider Settings
          </button>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-4 border-t border-[var(--border-hairline)] pt-6 sm:grid-cols-3">
          <div>
            <p className="text-xs font-semibold text-[var(--ink-primary)]">1. Live Microphone</p>
            <p className="mt-1 text-xs text-[var(--ink-muted)]">
              Browser Web Speech API (`en-IN`, `hi-IN`, `ta-IN`) with explicit consent.
            </p>
          </div>
          <div>
            <p className="text-xs font-semibold text-[var(--ink-primary)]">2. Progressive Intelligence</p>
            <p className="mt-1 text-xs text-[var(--ink-muted)]">
              Automatic concept detection &amp; async research without pausing transcription.
            </p>
          </div>
          <div>
            <p className="text-xs font-semibold text-[var(--ink-primary)]">3. Sourced Insights</p>
            <p className="mt-1 text-xs text-[var(--ink-muted)]">
              Real references from Tavily/Wikipedia with clear evidence labels.
            </p>
          </div>
        </div>
      </div>
    </main>
  );
}
