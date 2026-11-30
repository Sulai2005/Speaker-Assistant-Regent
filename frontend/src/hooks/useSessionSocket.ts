"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type {
  FollowUpEntry,
  KnowledgeCard,
  ProviderStatusMap,
  SessionMode,
  SessionSummary,
  TranscriptSegment,
} from "@/types/session";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

export function useSessionSocket() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [mode, setMode] = useState<SessionMode>("live");
  const [connected, setConnected] = useState(false);
  const [active, setActive] = useState(false);
  const [demoRunning, setDemoRunning] = useState(false);
  const [language, setLanguage] = useState("en-IN");
  const [currentTopic, setCurrentTopic] = useState("");
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [partialText, setPartialText] = useState("");
  const [transcript, setTranscript] = useState<TranscriptSegment[]>([]);
  const [cards, setCards] = useState<KnowledgeCard[]>([]);
  const [researchingTopics, setResearchingTopics] = useState<string[]>([]);
  const [followups, setFollowups] = useState<FollowUpEntry[]>([]);
  const [providerStatus, setProviderStatus] = useState<ProviderStatusMap | null>(null);
  const [summary, setSummary] = useState<SessionSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);

  const refreshProviderStatus = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/providers/status`);
      if (res.ok) {
        setProviderStatus(await res.json());
      }
    } catch {
      // Backend may still be booting
    }
  }, []);

  const updateProviderSelection = useCallback(
    async (
      provider: "auto" | "openrouter" | "gemini",
      openrouterModel?: string,
      geminiModel?: string
    ) => {
      const res = await fetch(`${API_URL}/api/providers/select`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          provider,
          openrouter_model: openrouterModel,
          gemini_model: geminiModel,
        }),
      });
      if (res.ok) {
        setProviderStatus(await res.json());
      }
    },
    []
  );

  useEffect(() => {
    refreshProviderStatus();
  }, [refreshProviderStatus]);

  useEffect(() => {
    if (!active) return;
    const timer = setInterval(() => {
      setElapsedSeconds((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(timer);
  }, [active]);

  const connectSession = useCallback(
    async (
      selectedMode: SessionMode = mode,
      selectedLanguage = language,
      sessionTitle = "Live Lecture Session"
    ): Promise<string | null> => {
      setError(null);
      setSummary(null);
      setTranscript([]);
      setCards([]);
      setFollowups([]);
      setPartialText("");
      setCurrentTopic("");
      setElapsedSeconds(0);
      setResearchingTopics([]);
      setMode(selectedMode);
      setLanguage(selectedLanguage);

      try {
        const res = await fetch(`${API_URL}/api/sessions`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode: selectedMode,
            language: selectedLanguage,
            title: sessionTitle,
          }),
        });
        if (!res.ok) throw new Error("Failed to create session");
        const data = await res.json();
        const id: string = data.session_id;
        setSessionId(id);
        setActive(true);

        if (wsRef.current) {
          wsRef.current.close();
        }

        const ws = new WebSocket(`${WS_URL}/ws/session/${id}`);
        wsRef.current = ws;

        ws.onopen = () => setConnected(true);
        ws.onclose = () => setConnected(false);
        ws.onerror = () => setError("WebSocket connection error. Check backend on port 8000.");

        ws.onmessage = (evt) => {
          const msg = JSON.parse(evt.data);
          switch (msg.event) {
            case "transcript.partial":
              setPartialText(msg.text || "");
              break;
            case "transcript.final":
              setPartialText("");
              setTranscript((prev) => [
                ...prev,
                {
                  segment_id: msg.segment_id,
                  text: msg.text,
                  is_final: true,
                  timestamp: msg.timestamp,
                },
              ]);
              break;
            case "topic.updated":
              setCurrentTopic(msg.topic || "");
              break;
            case "concept.detected":
              setResearchingTopics((prev) =>
                prev.includes(msg.topic) ? prev : [...prev, msg.topic]
              );
              break;
            case "research.failed":
              setResearchingTopics([]);
              break;
            case "provider.error":
              setResearchingTopics([]);
              setError(`Live ${msg.provider} error: ${msg.message}`);
              break;
            case "knowledge_card.created":
            case "knowledge_card.updated": {
              const card: KnowledgeCard = msg.card;
              setResearchingTopics((prev) => prev.filter((t) => t !== card.topic));
              setCards((prev) => {
                const idx = prev.findIndex((c) => c.concept_id === card.concept_id);
                if (idx >= 0) {
                  const next = [...prev];
                  next[idx] = card;
                  return next;
                }
                return [card, ...prev];
              });
              break;
            }
            case "followup.answered":
              setFollowups((prev) => [
                ...prev,
                {
                  question: msg.question,
                  answer: msg.answer,
                  evidence_status: msg.evidence_status,
                  timestamp: msg.timestamp,
                },
              ]);
              break;
            case "session.ended":
              setActive(false);
              setDemoRunning(false);
              setSummary(msg.summary);
              break;
          }
        };

        return id;
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unable to start session");
        return null;
      }
    },
    [language, mode]
  );

  const startDemo = useCallback(async () => {
    let id = sessionId;
    if (!id || !active || mode !== "demo") {
      id = await connectSession("demo", language, "Demo Lecture — AI & RAG");
    }
    if (!id) return;

    setDemoRunning(true);
    await fetch(`${API_URL}/api/sessions/${id}/demo/start`, { method: "POST" });
  }, [active, connectSession, language, mode, sessionId]);

  const sendPartialTranscript = useCallback((segmentId: string, text: string) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({ event: "transcript.partial", segment_id: segmentId, text })
      );
    } else {
      setPartialText(text);
    }
  }, []);

  const sendFinalTranscript = useCallback((segmentId: string, text: string) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(
        JSON.stringify({ event: "transcript.final", segment_id: segmentId, text })
      );
    }
  }, []);

  const askFollowUp = useCallback(
    async (question: string) => {
      const trimmed = question.trim();
      if (!trimmed) return;

      let id = sessionId;
      if (!id) {
        id = await connectSession(mode, language);
      }
      if (!id) return;

      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ event: "followup.ask", question: trimmed }));
      } else {
        const res = await fetch(`${API_URL}/api/sessions/${id}/followup`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: trimmed }),
        });
        if (!res.ok) {
          setError("Follow-up failed: Live LLM provider unavailable.");
        }
      }
    },
    [connectSession, language, mode, sessionId]
  );

  const endSession = useCallback(async () => {
    if (!sessionId) return;
    await fetch(`${API_URL}/api/sessions/${sessionId}/end`, { method: "POST" });
    setActive(false);
    setDemoRunning(false);
  }, [sessionId]);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
    };
  }, []);

  return {
    sessionId,
    mode,
    setMode,
    connected,
    active,
    demoRunning,
    language,
    setLanguage,
    currentTopic,
    elapsedSeconds,
    partialText,
    transcript,
    cards,
    researchingTopics,
    followups,
    providerStatus,
    refreshProviderStatus,
    updateProviderSelection,
    summary,
    error,
    connectSession,
    startDemo,
    sendPartialTranscript,
    sendFinalTranscript,
    askFollowUp,
    endSession,
  };
}
