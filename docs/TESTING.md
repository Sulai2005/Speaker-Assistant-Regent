# Testing & Acceptance Criteria

## Automated Backend Tests (`backend/tests/`)

- `test_demo_pipeline.py`: Verifies session creation, `transcript.final` concept detection, deduplication of repeated concepts, async knowledge card generation, follow-up response without keys, and provider status endpoint.

## Manual Verification Checklist

| Check | Expected Result | Status |
|---|---|---|
| Open without `.env` | Main screen loads, Demo Mode active | Pending |
| Start Demo | Transcript streams, concept detected, card appears | Pending |
| Ask follow-up | Contextual answer returned without Gemini key | Pending |
| `docker compose up --build` | Starts frontend (3000) & backend (8000) | Pending (requires Docker host) |
