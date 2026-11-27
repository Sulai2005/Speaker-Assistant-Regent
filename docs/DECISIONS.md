# Technical Decisions Log

## 2026-11-27 — Milestone 1 Decisions

1. **Browser Web Speech API over LiveKit for MVP**: Avoids dual audio pipelines and external WebRTC setup on the 3-day critical path. LiveKit remains a post-MVP adapter.
2. **Unified Event Pipeline**: Demo Mode and Live Mode both emit `transcript.final` into the same FastAPI service pipeline, ensuring no separate demo codepath diverges from production behavior.
3. **In-Memory Session Store**: Avoids Redis/Postgres setup overhead for single-instance hackathon evaluation.
4. **Backend-Only API Keys**: `GEMINI_API_KEY` and `TAVILY_API_KEY` are never exposed to the browser; Settings only reads safe boolean/status indicators.
5. **Monochrome Design System**: Strictly black, white, charcoal, and neutral greys for high readability in classroom/lecture contexts.
