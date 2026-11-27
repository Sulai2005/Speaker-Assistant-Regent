# Architecture — Speaker Assistant | Regent

## Unified Event Pipeline

Demo Mode and Live Mode share the **exact same backend event pipeline**:

```text
               Transcript Input
                      │
          ┌───────────┴───────────┐
          │                       │
      Demo Mode               Live Mode
   (Scripted Events)       (Browser Web Speech)
          │                       │
          └───────────┬───────────┘
                      ▼
          FastAPI WebSocket (/ws/session/{id})
                      │
          ┌───────────┴───────────┐
          │                       │
   transcript.partial      transcript.final
   (UI update only)        (Trigger analysis)
                                  │
                                  ▼
                          Context Detection
                      (Deduplicate by concept_id)
                                  │
                                  ▼
                    Async Background Research
                    (Non-blocking, request_id)
                                  │
                                  ▼
                       Knowledge Card Update
                     (demo / verified / unverified)
                                  │
                                  ▼
                       Follow-up Assistant
                    (Session context + cards)
```

## Key Architectural Rules

1. **Non-blocking research**: Background search and card generation run via `asyncio.create_task` so `transcript.partial` and `transcript.final` never stall.
2. **Finalized-only AI triggers**: Only `transcript.final` segments trigger concept detection; `transcript.partial` updates the UI only.
3. **Concept deduplication**: Each detected concept gets a normalized `concept_id` (slug). Repeated mentions do not re-trigger search.
4. **In-memory session store**: Sufficient for single-instance MVP; no Redis/Celery/PostgreSQL.
5. **Key safety**: Provider keys (`GEMINI_API_KEY`, `TAVILY_API_KEY`) stay on the backend only. Settings exposes status (`configured` / `key not set`), never secret values.
