# Round 2 Release Checklist — Speaker Assistant | Regent

## Repository & Security
- [x] Public GitHub repo (`Sulai2005/Speaker-Assistant-Regent`)
- [x] `.env` excluded by `.gitignore`, `.env.example` complete with placeholders
- [x] No raw API keys exposed in frontend or `/api/providers/status`
- [x] >300 lines of original application code across FastAPI backend + Next.js frontend

## Product & Architecture
- [x] All 5 monochrome screens implemented (Welcome, Setup, Live 3-panel, Summary, Settings)
- [x] Zero-key Demo Mode works end-to-end
- [x] Live Mode integrates Gemini Flash (`gemini-3.8-flash`), Tavily, and Wikipedia fallback
- [x] Single-controller Web Speech API (`en-IN`, `hi-IN`, `ta-IN`) with bounded retry

## Verification & Submission Gates
- [x] Backend unit & integration tests pass (`14/14`)
- [x] Frontend TypeScript & production build pass
- [ ] Clean-clone `docker compose up --build` validated on a Docker-enabled host
- [ ] Chrome live microphone test recorded for `en-IN`, `hi-IN`, `ta-IN`
- [ ] ≤3-min YouTube video uploaded (Public or Unlisted)
- [ ] Pitch deck exported as PDF (≤30 pages, ≤10 MB)
