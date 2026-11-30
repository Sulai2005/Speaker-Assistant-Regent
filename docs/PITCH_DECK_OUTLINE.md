# Pitch Deck Outline (PDF ≤ 30 pages, ≤ 10 MB)

> **Note:** Evaluators read the text in the PDF, not just images. Keep every slide concise and text-readable. Clearly distinguish **projected pilot targets** from **measured results**.

1. **Slide 1 — Title**: Speaker Assistant | Regent — Real-Time Contextual Learning Companion (Inclusive Education).
2. **Slide 2 — The Problem**: Students in Indian classrooms lose context when encountering unfamiliar technical terms mid-lecture.
3. **Slide 3 — The Solution**: Voice-first background companion that listens with consent, detects concepts, retrieves sources, and answers follow-ups without interrupting the lecture.
4. **Slide 4 — Target Users & Market**: Indian college students, workshop attendees, and self-learners. Initial pilot target: 100–200 students across 5–10 classrooms (projected target, not yet measured).
5. **Slide 5 — End-to-End User Workflow**: Welcome → Setup & Consent → Live 3-Panel Session (Transcript | Knowledge Cards | Follow-up) → Summary.
6. **Slide 6 — Technical Architecture**: Next.js monochrome frontend + Browser Web Speech API + FastAPI unified WebSocket pipeline + async research.
7. **Slide 7 — Third-Party Dependencies & Free-Tier Strategy**:
   - Web Speech API (free, Chrome/Edge; Demo Mode fallback)
   - Gemini Flash (`gemini-3.8-flash`, AI Studio free tier; transparent error + Demo fallback)
   - Tavily (1,000 credits/mo; Wikipedia REST API keyless fallback)
   - Docker Compose (reproducible local execution)
8. **Slide 8 — Privacy & Safety**: Consent-gated mic, in-memory sessions, backend-only keys, synthetic demo lectures, honest evidence badges (`demo`, `source_backed`, `no_sources`).
9. **Slide 9 — Go-To-Market & Pilot Plan**: Validate with 5–10 college classrooms; measure time-to-understand (target ≥30% reduction) and card usefulness (target ≥70% helpful).
10. **Slide 10 — Risks & Mitigations**: Recognition accuracy on accents/code-mixing, API rate limits, and misinformation (mitigated via source links and explicit `no_sources` labelling).
