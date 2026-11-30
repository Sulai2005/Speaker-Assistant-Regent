"use client";

import type { ProviderStatusMap } from "@/types/session";

interface SettingsScreenProps {
  language: string;
  onLanguageChange: (lang: string) => void;
  providerStatus: ProviderStatusMap | null;
  onRefreshStatus: () => void;
  onBack: () => void;
}

export function SettingsScreen({
  language,
  onLanguageChange,
  providerStatus,
  onRefreshStatus,
  onBack,
}: SettingsScreenProps) {
  const providers = providerStatus?.providers;

  return (
    <main className="mx-auto w-full max-w-2xl flex-1 px-6 py-10">
      <div className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-8">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[var(--ink-muted)]">
              Settings
            </p>
            <h2 className="text-xl font-semibold text-[var(--ink-primary)]">
              Language &amp; Provider Status
            </h2>
          </div>
          <button
            type="button"
            onClick={onBack}
            className="border border-[var(--border-hairline)] px-3 py-1.5 text-xs font-medium text-[var(--ink-primary)] hover:border-[var(--border-active)]"
          >
            Back
          </button>
        </div>

        <div className="mb-6">
          <label
            htmlFor="settings-lang"
            className="mb-2 block text-xs font-semibold uppercase tracking-wide text-[var(--ink-primary)]"
          >
            Default Recognition Language
          </label>
          <select
            id="settings-lang"
            value={language}
            onChange={(e) => onLanguageChange(e.target.value)}
            className="w-full border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-3 py-2 text-sm text-[var(--ink-primary)] focus:border-[var(--border-active)] focus:outline-none"
          >
            <option value="en-IN">English (India) — en-IN</option>
            <option value="hi-IN">Hindi — hi-IN</option>
            <option value="ta-IN">Tamil — ta-IN</option>
          </select>
        </div>

        <div className="mb-6 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-semibold uppercase tracking-wide text-[var(--ink-primary)]">
              Backend Providers
            </h3>
            <button
              type="button"
              onClick={onRefreshStatus}
              className="text-xs underline text-[var(--ink-secondary)] hover:text-[var(--ink-primary)]"
            >
              Refresh
            </button>
          </div>

          {[
            { label: "Speech-to-Text", value: providers?.stt.name ?? "Web Speech API", status: providers?.stt.status ?? "browser-dependent" },
            { label: "LLM Reasoning", value: providers?.llm.name ?? "Gemini Flash", status: providers?.llm.status ?? "key not set" },
            { label: "Web Research", value: `${providers?.search.name ?? "Tavily"} (Fallback: ${providers?.search.fallback ?? "Wikipedia"})`, status: providers?.search.status ?? "key not set" },
          ].map((item) => (
            <div
              key={item.label}
              className="flex items-center justify-between border border-[var(--border-hairline)] bg-[var(--bg-surface)] px-4 py-3 text-xs"
            >
              <div>
                <p className="font-semibold text-[var(--ink-primary)]">{item.label}</p>
                <p className="text-[var(--ink-muted)]">{item.value}</p>
              </div>
              <span className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-2.5 py-1 font-medium uppercase tracking-wide text-[var(--ink-primary)]">
                {item.status}
              </span>
            </div>
          ))}
        </div>

        <p className="text-xs leading-relaxed text-[var(--ink-muted)]">
          API keys are configured strictly on the backend via <code>.env</code> and are never
          exposed to browser JavaScript. Demo Mode remains fully functional with zero keys.
        </p>
      </div>
    </main>
  );
}
