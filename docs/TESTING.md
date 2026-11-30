# Testing & Acceptance Criteria

## Automated Backend Tests (`backend/tests/`)

Run with: `.\.venv\Scripts\python -m pytest -v`

- `test_demo_pipeline.py`: Health & provider status without keys, 404 handling, partial transcript suppression, unified detection/dedupe/follow-up, research failure (`research.failed` + fallback), non-blocking slow research + task cleanup.
- `test_day2_providers.py`: Gemini missing-key error (no silent mock), Live mode `provider.error`, Tavily → Wikipedia fallback, `no_sources` status.
- `test_release_coverage.py`: Secret non-exposure, WebSocket reconnect & invalid JSON handling, Gemini 200/malformed/429/timeout, Tavily success & all-search-fail.

## Frontend Verification

- TypeScript check: `npx tsc --noEmit`
- Production build: `npm run build`

## Manual Verification Checklist

| Check | Expected Result | Status |
|---|---|---|
| Open without `.env` | Welcome screen loads, Demo Mode works | PASS (local HTTP/WS verified) |
| Start Demo | Transcript streams, concept detected, card appears | PASS (local WS E2E verified) |
| Ask follow-up | Contextual answer returned without Gemini key | PASS (local WS E2E verified) |
| Chrome Live Mic (`en-IN`/`hi-IN`/`ta-IN`) | Real speech → transcript → card → follow-up | Pending manual Chrome test |
| `docker compose up --build` | Starts frontend (3000) & backend (8000) | NOT TESTED (Docker not installed locally) |
