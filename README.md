# Speaker Assistant | Regent

A real-time, voice-first **lecture intelligence assistant** built for **Inclusive Education** (SCALER Build for Bharat Round 2).

Regent listens to a live lecture through the laptop microphone, transcribes speech in real time, tracks the rolling lecture context, detects unfamiliar technical concepts automatically, researches supporting sources in the background, and displays structured knowledge cards while the lecturer continues speaking.

## How It Works

1. **Live Microphone & Speech Recognition**: Browser Web Speech API (`en-IN`, `hi-IN`, `ta-IN`) captures speech with explicit consent, displays interim text immediately, and sends finalized sentences over WebSocket.
2. **Rolling Lecture Context**: FastAPI (`SessionManager`) maintains a rolling window of finalized segments and uses Gemini (`gemini-2.5-flash-lite` with `gemini-3-flash-preview` fallback) to track the current topic and detect unfamiliar concepts without blocking transcription.
3. **Async Background Research**: Tavily Search (with keyless Wikipedia REST fallback and session-level query caching) retrieves real references asynchronously.
4. **Intelligence Feed & Follow-ups**: Knowledge cards appear automatically with simple explanations, real-world examples, technical details, related concepts, source links, and honest evidence badges (`source_backed`, `no_sources`, `demo`). A compact follow-up panel supports text and voice questions.

## Prerequisites

- **Local Dev**: Python 3.12+, Node.js 22+, Chrome or Edge (for Web Speech API).
- **Docker**: Docker & Docker Compose.
- **Live Mode (optional)**: Free-tier `GEMINI_API_KEY` (Google AI Studio) and optional `TAVILY_API_KEY`.

## Quickstart with Docker Compose (Zero Keys Required)

```bash
git clone https://github.com/Sulai2005/Speaker-Assistant-Regent.git
cd Speaker-Assistant-Regent
docker compose up --build
```

Open **http://localhost:3000**. No `.env` file is required to run **Demo Mode**.

## Local Development

### Backend (FastAPI)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

## Live Mode vs. Demo Mode

- **Live Mode (Primary)**: Copy `.env.example` to `.env`, add your `GEMINI_API_KEY` (and optional `TAVILY_API_KEY`), open `http://localhost:3000` in Chrome, click **Start Live Mic Session**, grant microphone permission, and speak naturally.
- **Demo Mode (Evaluator Fallback)**: Works with zero API keys using scripted lecture segments labelled `demo`.

## Troubleshooting & Known Limitations

- **Microphone denied / unsupported**: Use Chrome or Edge on `http://localhost:3000` and allow microphone access in site settings.
- **Live Mode errors**: Check `Settings` in the UI to verify `GEMINI_API_KEY` is `configured`. Live Mode never fakes AI responses with mock data if a key is missing.
- See [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) and [docs/TESTING.md](docs/TESTING.md) for full details.

## Living Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API & WebSocket Reference](docs/API_REFERENCE.md)
- [Environment Variables](docs/ENVIRONMENT_VARIABLES.md)
- [Demo Script (3-Min Live Voice)](docs/DEMO_SCRIPT.md)
- [Release Checklist](docs/RELEASE_CHECKLIST.md)
- [Known Limitations](docs/KNOWN_LIMITATIONS.md)
