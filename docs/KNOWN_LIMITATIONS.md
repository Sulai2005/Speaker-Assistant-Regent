# Known Limitations & Honest Constraints

1. **Browser Speech Recognition**: Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) is supported in Chromium-based browsers (Chrome, Edge) and is not Baseline across all browsers. Accuracy for `hi-IN`, `ta-IN`, and code-mixed speech depends on the browser's speech service.
2. **In-Memory Session State**: Sessions live in FastAPI process memory for the single-instance MVP; restarting the backend clears active sessions.
3. **Free-Tier Quotas & Transient Demand**:
   - Google AI Studio free tier has rate limits and may return `503` during high demand (retried once with 1s backoff; transparent error emitted if still unavailable).
   - Tavily free tier is capped at 1,000 credits/month (falls back to keyless Wikipedia REST API).
4. **Docker Local Verification**: `docker` is not installed on the development machine, so `docker compose up --build` must be verified on a Docker-enabled host or CI before final submission.
