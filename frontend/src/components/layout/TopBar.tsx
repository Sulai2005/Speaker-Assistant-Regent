"use client";

interface TopBarProps {
  connected: boolean;
  active: boolean;
  language: string;
  onLanguageChange: (lang: string) => void;
  onEndSession: () => void;
}

export function TopBar({
  connected,
  active,
  language,
  onLanguageChange,
  onEndSession,
}: TopBarProps) {
  return (
    <header className="flex flex-wrap items-center justify-between gap-4 border-b border-[var(--border-hairline)] bg-[var(--bg-primary)] px-6 py-4">
      <div className="flex items-center gap-3">
        <span className="text-sm font-bold tracking-[0.16em] uppercase text-[var(--ink-primary)]">
          REGENT
        </span>
        <span className="text-[var(--ink-muted)]">/</span>
        <span className="text-sm font-medium text-[var(--ink-secondary)]">
          Speaker Assistant
        </span>
        <span className="ml-2 border border-[var(--border-hairline)] bg-[var(--bg-surface)] px-2 py-0.5 text-xs font-medium text-[var(--ink-secondary)]">
          Demo Mode · Zero Keys
        </span>
      </div>

      <div className="flex items-center gap-3">
        <span className="flex items-center gap-1.5 text-xs text-[var(--ink-secondary)]">
          <span
            className={`inline-block h-2 w-2 rounded-full ${
              connected ? "bg-[var(--ink-primary)]" : "border border-[var(--ink-muted)]"
            }`}
          />
          {connected ? "Connected" : "Idle"}
        </span>

        <select
          aria-label="Recognition language"
          value={language}
          onChange={(e) => onLanguageChange(e.target.value)}
          className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-2.5 py-1.5 text-xs font-medium text-[var(--ink-primary)] focus:border-[var(--border-active)] focus:outline-none"
        >
          <option value="en-IN">English (India)</option>
          <option value="hi-IN">Hindi (hi-IN)</option>
          <option value="ta-IN">Tamil (ta-IN)</option>
        </select>

        {active && (
          <button
            type="button"
            onClick={onEndSession}
            className="border border-[var(--border-active)] bg-[var(--bg-primary)] px-3 py-1.5 text-xs font-medium text-[var(--ink-primary)] transition hover:bg-[var(--bg-subtle)]"
          >
            End Session
          </button>
        )}
      </div>
    </header>
  );
}
