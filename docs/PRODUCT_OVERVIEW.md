# Product Overview — Speaker Assistant | Regent

- **Theme**: Inclusive Education (Round 2)
- **Target Users**: College students and learners in India attending technical lectures, workshops, and discussions.
- **Problem**: When students encounter unfamiliar technical terms (e.g., *vector embeddings*, *RAG*, *HTTP 502*), searching manually forces them to switch apps and lose the thread of the lecture.
- **Solution**: Speaker Assistant listens with explicit consent, detects unfamiliar concepts in real time, researches them in the background without interrupting transcription, and displays concise, source-labelled knowledge cards + a voice/text follow-up assistant.

## MVP Scope Boundary

- **Included**: Single-session in-memory state, zero-key Demo Mode, browser Web Speech API (`en-IN`, `hi-IN`, `ta-IN`), async background research (Tavily / Wikipedia fallback), monochrome 3-panel Live Session UI, follow-up assistant.
- **Deferred**: LiveKit WebRTC rooms, persistent databases (PostgreSQL/Redis), multi-user auth, spoken TTS replies.
