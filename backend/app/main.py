from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import httpx

from app.config import get_settings
from app.providers.llm.gemini import GeminiLLMProvider
from app.providers.llm.mock import MockLLMProvider
from app.providers.llm.openrouter import OpenRouterLLMProvider
from app.providers.llm.router import FailoverLLMProvider, ProviderChoice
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

openrouter_provider = OpenRouterLLMProvider(
    api_key=settings.openrouter_api_key,
    model=settings.openrouter_model,
)
gemini_provider = GeminiLLMProvider(
    api_key=settings.gemini_api_key,
    model=settings.gemini_model,
)
initial_choice: ProviderChoice = (
    settings.llm_provider if settings.llm_provider in ("auto", "openrouter", "gemini") else "auto"  # type: ignore[assignment]
)
live_llm_router = FailoverLLMProvider(
    openrouter=openrouter_provider,
    gemini=gemini_provider,
    has_openrouter_key=bool(settings.openrouter_api_key),
    has_gemini_key=bool(settings.gemini_api_key),
    mode=initial_choice,
)

session_manager = SessionManager(
    llm=MockLLMProvider(),
    search=MockSearchProvider(),
    live_llm=live_llm_router,
    live_search=live_search,
)


class ProviderSelectRequest(BaseModel):
    provider: ProviderChoice
    openrouter_model: str | None = None
    gemini_model: str | None = None


class TTSRequest(BaseModel):
    text: str


@app.post("/api/tts")
async def synthesize_tts(payload: TTSRequest) -> Response:
    """Optional TTS synthesis via OpenRouter HeyGen Voice Turbo (44.1kHz mono PCM -> WAV)."""
    import io
    import wave

    text = payload.text.strip()[:4500]
    if not text:
        raise HTTPException(status_code=400, detail="Text is required")
    if not settings.openrouter_api_key:
        raise HTTPException(status_code=503, detail="OPENROUTER_API_KEY is not set")

    headers = {
        "Authorization": f"Bearer {settings.openrouter_api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": settings.openrouter_tts_model,
        "input": text,
        "voice": "nadine",
        "response_format": "pcm",
    }
    async with httpx.AsyncClient(timeout=25.0) as client:
        resp = await client.post(
            "https://openrouter.ai/api/v1/audio/speech",
            headers=headers,
            json=body,
        )
        if resp.status_code >= 400:
            raise HTTPException(
                status_code=502,
                detail=f"OpenRouter TTS error ({resp.status_code})",
            )

        wav_buf = io.BytesIO()
        with wave.open(wav_buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(44100)
            wf.writeframes(resp.content)
        return Response(content=wav_buf.getvalue(), media_type="audio/wav")


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "demo_mode": settings.demo_mode,
        "version": "0.2.0",
    }


@app.get("/api/providers/status")
async def providers_status() -> dict:
    any_llm_configured = bool(settings.openrouter_api_key or settings.gemini_api_key)
    return {
        "demo_mode": settings.demo_mode,
        "active_llm_provider": live_llm_router.mode,
        "openrouter_model": openrouter_provider.model,
        "gemini_model": gemini_provider._model,
        "providers": {
            "stt": {
                "name": "Browser Web Speech API",
                "status": "browser-dependent",
            },
            "llm": {
                "name": f"Router ({live_llm_router.mode})",
                "status": "configured" if any_llm_configured else "key not set",
            },
            "openrouter": {
                "name": f"OpenRouter ({openrouter_provider.model})",
                "status": "configured" if settings.openrouter_api_key else "key not set",
            },
            "gemini": {
                "name": f"Gemini ({gemini_provider._model})",
                "status": "configured" if settings.gemini_api_key else "key not set",
            },
            "search": {
                "name": "Tavily",
                "status": "configured" if settings.tavily_api_key else "key not set",
                "fallback": "Wikipedia REST API",
            },
        },
    }


@app.post("/api/providers/select")
async def select_provider(payload: ProviderSelectRequest) -> dict:
    live_llm_router.mode = payload.provider
    if payload.openrouter_model:
        openrouter_provider.model = payload.openrouter_model
    if payload.gemini_model:
        gemini_provider._model = payload.gemini_model.strip() or gemini_provider._model
    return await providers_status()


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
