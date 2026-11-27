# Speaker Assistant | Regent

A voice-first, real-time contextual learning companion for Indian students. Built for **Round 2 (Inclusive Education)** — runs out of the box with `docker compose up` and **zero API keys** via Demo Mode, while sharing the exact same event pipeline for live browser speech recognition and free-tier AI/search providers.

## Quickstart (Zero Keys Required)

```bash
git clone <repository-url>
cd regent
docker compose up --build
```

Open **http://localhost:3000** in your browser.

For local development without Docker, see [docs/DEVELOPMENT_QUICKSTART.md](docs/DEVELOPMENT_QUICKSTART.md).

## Key Features (Milestone 1)

- **Unified Event Pipeline**: Demo Mode and Live Mode emit the exact same typed WebSocket events (`transcript.partial`, `transcript.final`, `concept.detected`, `research.started`, `research.completed`, `knowledge_card.updated`, `followup.answered`, `session.ended`).
- **Non-Blocking Research**: Transcript delivery never pauses while background research runs.
- **Evidence Transparency**: Cards clearly distinguish `demo`, `verified` (external source), `partial`, and `unverified` states.
- **Zero-Key Demo Mode**: Full lecture walkthrough (*Introduction to AI & RAG: Embeddings & Vector Databases*) with concept detection, knowledge cards, and contextual follow-up answers.

## Living Documentation

All architecture, wireframe, API, testing, and deployment docs live in [`docs/`](docs/):

- [Product Overview](docs/PRODUCT_OVERVIEW.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Wireframe & Monochrome Design System](docs/WIREFRAME.md)
- [API & WebSocket Event Reference](docs/API_REFERENCE.md)
- [Development Quickstart](docs/DEVELOPMENT_QUICKSTART.md)
- [Docker Guide](docs/DOCKER_GUIDE.md)
- [Environment Variables](docs/ENVIRONMENT_VARIABLES.md)
- [Testing](docs/TESTING.md)
- [Decisions Log](docs/DECISIONS.md)
- [Changelog](docs/CHANGELOG.md)
