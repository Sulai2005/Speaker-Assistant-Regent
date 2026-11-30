# API & WebSocket Event Reference

## REST Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check (`{"status": "ok", "demo_mode": true}`) |
| `GET` | `/api/providers/status` | Safe provider configuration status (`configured` / `key not set`) |
| `POST` | `/api/sessions` | Create a new in-memory session (`mode`: `"demo"` or `"live"`, `language`: `"en-IN"`) |
| `GET` | `/api/sessions/{session_id}` | Get current session state, transcript, cards, and follow-ups |
| `POST` | `/api/sessions/{session_id}/demo/start` | Start deterministic demo playback on the session |
| `POST` | `/api/sessions/{session_id}/followup` | Submit a follow-up question (`{"question": "..."}`) |
| `POST` | `/api/sessions/{session_id}/end` | End the session and emit `session.ended` |

## WebSocket Endpoint

- `WS /ws/session/{session_id}`

### Server → Client Events

- `session.started`: `{ event, session_id, mode, language, timestamp }`
- `transcript.partial`: `{ event, session_id, segment_id, text, timestamp }`
- `transcript.final`: `{ event, session_id, segment_id, text, timestamp }`
- `concept.detected`: `{ event, session_id, concept_id, topic, trigger, timestamp }`
- `topic.updated`: `{ event, session_id, topic, timestamp }`
- `research.started`: `{ event, session_id, concept_id, request_id, timestamp }`
- `research.completed`: `{ event, session_id, concept_id, request_id, source_count, timestamp }`
- `research.failed`: `{ event, session_id, concept_id, request_id, error, timestamp }`
- `knowledge_card.created`: `{ event, session_id, card: { concept_id, topic, trigger, explanation, examples, why_it_matters, technical_details, related_concepts, sources, evidence_status, status } }`
- `knowledge_card.updated`: `{ event, session_id, card: { ... } }`
- `followup.requested`: `{ event, session_id, question, timestamp }`
- `followup.answered`: `{ event, session_id, question, answer, evidence_status, timestamp }`
- `provider.error`: `{ event, session_id, provider, message, timestamp }`
- `session.ended`: `{ event, session_id, summary: { title, duration_seconds, total_segments, total_cards, concepts }, timestamp }`

### Client → Server Events

- `{ "event": "transcript.partial", "segment_id": "...", "text": "..." }`
- `{ "event": "transcript.final", "segment_id": "...", "text": "..." }`
- `{ "event": "followup.ask", "question": "..." }`
- `{ "event": "demo.start" }`
- `{ "event": "session.end" }`
