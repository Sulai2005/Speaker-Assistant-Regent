# Environment Variables

See `.env.example` in the repository root.

| Variable | Default | Purpose |
|---|---|---|
| `DEMO_MODE` | `true` | Enables zero-key deterministic demo mode |
| `BACKEND_HOST` | `0.0.0.0` | FastAPI bind host |
| `BACKEND_PORT` | `8000` | FastAPI bind port |
| `CORS_ORIGINS` | `http://localhost:3000` | Allowed frontend origins |
| `LLM_PROVIDER` | `auto` | `auto` (failover), `openrouter`, or `gemini` |
| `GEMINI_API_KEY` | *(empty)* | Optional Google AI Studio free-tier key |
| `GEMINI_MODEL` | `gemini-2.5-flash-lite` | Gemini model identifier (falls back to `gemini-3-flash-preview` on 404/503) |
| `OPENROUTER_API_KEY` | *(empty)* | Optional OpenRouter API key (free models supported) |
| `OPENROUTER_MODEL` | `google/gemma-3-27b-it:free` | OpenRouter model identifier |
| `TAVILY_API_KEY` | *(empty)* | Optional Tavily free-tier search key |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | Browser-accessible backend HTTP URL |
| `NEXT_PUBLIC_WS_URL` | `ws://localhost:8000` | Browser-accessible backend WebSocket URL |
