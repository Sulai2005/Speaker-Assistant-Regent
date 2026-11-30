"use client";

import { useEffect, useState } from "react";
import type { ProviderStatusMap } from "@/types/session";

interface SettingsScreenProps {
  language: string;
  onLanguageChange: (lang: string) => void;
  providerStatus: ProviderStatusMap | null;
  onRefreshStatus: () => void;
  onUpdateProvider: (
    provider: "auto" | "openrouter" | "gemini",
    openrouterModel?: string,
    geminiModel?: string
  ) => Promise<void>;
  onBack: () => void;
}

const OPENROUTER_FREE_MODELS = [
  "baidu/ernie-5.5-flash-preview:free",
  "google/gemma-3-27b-it:free",
  "meta-llama/llama-3.3-70b-instruct:free",
  "qwen/qwen-2.5-72b-instruct:free",
];

const GEMINI_MODELS = [
  "gemini-2.5-flash-lite",
  "gemini-3-flash-preview",
];

export function SettingsScreen({
  language,
  onLanguageChange,
  providerStatus,
  onRefreshStatus,
  onUpdateProvider,
  onBack,
}: SettingsScreenProps) {
  const providers = providerStatus?.providers;
  const [selectedProvider, setSelectedProvider] = useState<"auto" | "openrouter" | "gemini">(
    providerStatus?.active_llm_provider ?? "auto"
  );
  const [orModel, setOrModel] = useState(
    providerStatus?.openrouter_model ?? "baidu/ernie-5.5-flash-preview:free"
  );
  const [gemModel, setGemModel] = useState(
    providerStatus?.gemini_model ?? "gemini-2.5-flash-lite"
  );
  const [savedMsg, setSavedMsg] = useState("");

  useEffect(() => {
    if (providerStatus?.active_llm_provider) {
      setSelectedProvider(providerStatus.active_llm_provider);
    }
    if (providerStatus?.openrouter_model) {
      setOrModel(providerStatus.openrouter_model);
    }
    if (providerStatus?.gemini_model) {
      setGemModel(providerStatus.gemini_model);
    }
  }, [providerStatus]);

  const handleSaveProvider = async () => {
    setSavedMsg("");
    await onUpdateProvider(selectedProvider, orModel, gemModel);
    setSavedMsg("Provider & model updated for Live Mode.");
  };

  return (
    <main className="mx-auto w-full max-w-2xl flex-1 px-6 py-10">
      <div className="border border-[var(--border-hairline)] bg-[var(--bg-primary)] p-8">
        <div className="mb-6 flex items-center justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[var(--ink-muted)]">
              Settings
            </p>
            <h2 className="text-xl font-semibold text-[var(--ink-primary)]">
              Language, LLM Model &amp; Provider Status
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

        <div className="mb-6 border border-[var(--border-hairline)] bg-[var(--bg-surface)] p-4">
          <p className="mb-3 text-xs font-semibold uppercase tracking-wide text-[var(--ink-primary)]">
            Live LLM Provider &amp; Model
          </p>

          <div className="mb-3 grid grid-cols-3 gap-2">
            {(["auto", "openrouter", "gemini"] as const).map((choice) => (
              <button
                key={choice}
                type="button"
                onClick={() => setSelectedProvider(choice)}
                className={`border px-3 py-2 text-xs font-medium uppercase ${
                  selectedProvider === choice
                    ? "border-[var(--border-active)] bg-[var(--bg-primary)] text-[var(--ink-primary)]"
                    : "border-[var(--border-hairline)] text-[var(--ink-secondary)]"
                }`}
              >
                {choice === "auto" ? "Auto (Failover)" : choice}
              </button>
            ))}
          </div>

          <div className="mb-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[var(--ink-secondary)]">
                OpenRouter Model
              </label>
              <select
                value={orModel}
                onChange={(e) => setOrModel(e.target.value)}
                className="w-full border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-2.5 py-1.5 text-xs text-[var(--ink-primary)]"
              >
                {OPENROUTER_FREE_MODELS.map((m) => (
                  <option key={m} value={m}>
                    {m}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-[11px] font-medium text-[var(--ink-secondary)]">
                Gemini Model
              </label>
              <select
                value={gemModel}
                onChange={(e) => setGemModel(e.target.value)}
                className="w-full border border-[var(--border-hairline)] bg-[var(--bg-primary)] px-2.5 py-1.5 text-xs text-[var(--ink-primary)]"
              >
                {GEMINI_MODELS.map((m) => (
                  <option key={m} value={m}>
                    {m}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="flex items-center justify-between">
            <span className="text-[11px] text-[var(--ink-muted)]">{savedMsg}</span>
            <button
              type="button"
              onClick={handleSaveProvider}
              className="bg-[var(--ink-primary)] px-4 py-1.5 text-xs font-medium text-white hover:opacity-85"
            >
              Apply Provider
            </button>
          </div>
        </div>

        <div className="mb-6 space-y-2.5">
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
            { label: "OpenRouter", value: providers?.openrouter?.name ?? orModel, status: providers?.openrouter?.status ?? "key not set" },
            { label: "Gemini", value: providers?.gemini?.name ?? gemModel, status: providers?.gemini?.status ?? "key not set" },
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
