# Changelog

## [0.2.0] — 2026-11-27 (Day 2 — Live Voice & Free-Tier Intelligence)

- Added `GeminiLLMProvider` (`backend/app/providers/llm/gemini.py`) with structured JSON output and explicit `GeminiProviderError` handling (no silent mock fallback in Live mode).
- Added `TavilySearchProvider` and `WikipediaSearchProvider` + `ChainedSearchProvider` fallback.
- Separated `demo` and `live` provider routing in `SessionManager`, with stale-result protection and `evidence_status` (`demo`, `source_backed`, `partial`, `no_sources`).
- Added single-controller `useSpeechRecognition` hook (`en-IN`, `hi-IN`, `ta-IN`) with bounded retry and lecture/follow-up mic handoff.
- Implemented all 5 monochrome screens: Welcome, Session Setup, Live Session (3 panels), Summary, and Settings.
- Expanded backend test suite to 10 tests (`test_demo_pipeline.py` + `test_day2_providers.py`).

## [0.1.0] — 2026-11-27 (Milestone 1 — Working Foundation)

- Initialized `regent/` repository structure and living `docs/`.
- Built FastAPI backend with WebSocket `/ws/session/{id}`, unified event schemas, in-memory session manager, concept deduplication, and zero-key Demo Mode engine.
- Built Next.js + TypeScript + Tailwind monochrome Live Session 3-panel UI.
- Added `docker-compose.yml`, `Dockerfile`s, and `.env.example`.
