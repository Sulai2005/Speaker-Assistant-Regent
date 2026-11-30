from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.providers.llm.gemini import GeminiLLMProvider
from app.providers.llm.mock import MockLLMProvider
from app.providers.search.mock import MockSearchProvider
from app.providers.search.tavily import TavilySearchProvider
from app.providers.search.wikipedia import ChainedSearchProvider, WikipediaSearchProvider
from app.schemas import CreateSessionRequest, FollowUpRequest
from app.services.sessions import SessionManager

settings = get_settings()

app = FastAPI(
    title="Speaker Assistant | Regent API",
    version="0.2.0",
    description="Unified Demo & Live event pipeline for Speaker Assistant | Regent.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

live_search = ChainedSearchProvider(
    primary=TavilySearchProvider(settings.tavily_api_key) if settings.tavily_api_key else None,
    fallback=WikipediaSearchProvider(),
)

session_manager = SessionManager(
    llm=MockLLMProvider(),
    search=MockSearchProvider(),
    live_llm=GeminiLLMProvider(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
    ),
    live_search=live_search,
)


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "demo_mode": settings.demo_mode,
        "version": "0.2.0",
    }


@app.get("/api/providers/status")
async def providers_status() -> dict:
    return {
        "demo_mode": settings.demo_mode,
        "providers": {
            "stt": {
                "name": "Browser Web Speech API",
                "status": "browser-dependent",
            },
            "llm": {
                "name": f"Gemini ({settings.gemini_model})",
                "status": "configured" if settings.gemini_api_key else "key not set",
            },
            "search": {
                "name": "Tavily",
                "status": "configured" if settings.tavily_api_key else "key not set",
                "fallback": "Wikipedia REST API",
            },
        },
    }


@app.post("/api/sessions")
async def create_session(payload: CreateSessionRequest) -> dict:
    state = session_manager.create_session(
        mode=payload.mode, language=payload.language, title=payload.title
    )
    return state.to_snapshot().model_dump()


@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str) -> dict:
    state = session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    return state.to_snapshot().model_dump()


@app.post("/api/sessions/{session_id}/demo/start")
async def start_demo(session_id: str) -> dict:
    ok = await session_manager.start_demo_playback(session_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Session not found or inactive")
    return {"status": "started", "session_id": session_id}


@app.post("/api/sessions/{session_id}/followup")
async def ask_followup(session_id: str, payload: FollowUpRequest) -> dict:
    entry = await session_manager.handle_followup(session_id, payload.question)
    if not entry:
        raise HTTPException(
            status_code=503,
            detail="Follow-up failed (session not found or Live LLM provider unavailable)",
        )
    return entry.model_dump()


@app.post("/api/sessions/{session_id}/end")
async def end_session(session_id: str) -> dict:
    summary = await session_manager.end_session(session_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session_id": session_id, "summary": summary}


@app.websocket("/ws/session/{session_id}")
async def session_websocket(websocket: WebSocket, session_id: str) -> None:
    state = await session_manager.connect_ws(session_id, websocket)
    if not state:
        await websocket.close(code=4004, reason="Session not found")
        return

    try:
        while True:
            try:
                data = await websocket.receive_json()
            except ValueError:
                await websocket.send_json(
                    {
                        "event": "provider.error",
                        "session_id": session_id,
                        "provider": "websocket",
                        "message": "Invalid JSON payload",
                    }
                )
                continue
            if not isinstance(data, dict):
                continue
            event = data.get("event")
            if event == "transcript.partial":
                await session_manager.handle_partial_transcript(
                    session_id,
                    str(data.get("segment_id", "")),
                    str(data.get("text", "")),
                )
            elif event == "transcript.final":
                await session_manager.handle_final_transcript(
                    session_id,
                    str(data.get("segment_id", "")),
                    str(data.get("text", "")),
                )
            elif event == "followup.ask":
                await session_manager.handle_followup(
                    session_id,
                    str(data.get("question", "")),
                )
            elif event == "demo.start":
                await session_manager.start_demo_playback(session_id)
            elif event == "session.end":
                await session_manager.end_session(session_id)
    except WebSocketDisconnect:
        session_manager.disconnect_ws(session_id, websocket)
