"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type {
  FollowUpEntry,
  KnowledgeCard,
  ProviderStatusMap,
  SessionSummary,
  TranscriptSegment,
} from "@/types/session";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

export function useSessionSocket() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [connected, setConnected] = useState(false);
  const [active, setActive] = useState(false);
  const [demoRunning, setDemoRunning] = useState(false);
  const [language, setLanguage] = useState("en-IN");
  const [partialText, setPartialText] = useState("");
  const [transcript, setTranscript] = useState<TranscriptSegment[]>([]);
  const [cards, setCards] = useState<KnowledgeCard[]>([]);
  const [researchingTopics, setResearchingTopics] = useState<string[]>([]);
  const [followups, setFollowups] = useState<FollowUpEntry[]>([]);
  const [providerStatus, setProviderStatus] = useState<ProviderStatusMap | null>(null);
  const [summary, setSummary] = useState<SessionSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    fetch(`${API_URL}/api/providers/status`)
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (data) setProviderStatus(data);
      })
      .catch(() => {
        // Backend may still be booting
      });
  }, []);

  const connectSession = useCallback(
    async (selectedLanguage = language): Promise<string | null> => {
      setError(null);
      setSummary(null);
      setTranscript([]);
      setCards([]);
      setFollowups([]);
      setPartialText("");
      setResearchingTopics([]);

      try {
        const res = await fetch(`${API_URL}/api/sessions`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ mode: "demo", language: selectedLanguage }),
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
            case "concept.detected":
              setResearchingTopics((prev) =>
                prev.includes(msg.topic) ? prev : [...prev, msg.topic]
              );
              break;
            case "research.failed":
              setResearchingTopics([]);
              break;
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
                return [...prev, card];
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
    [language]
  );

  const startDemo = useCallback(async () => {
    let id = sessionId;
    if (!id || !active) {
      id = await connectSession(language);
    }
    if (!id) return;

    setDemoRunning(true);
    await fetch(`${API_URL}/api/sessions/${id}/demo/start`, { method: "POST" });
  }, [active, connectSession, language, sessionId]);

  const askFollowUp = useCallback(
    async (question: string) => {
      const trimmed = question.trim();
      if (!trimmed) return;

      let id = sessionId;
      if (!id) {
        id = await connectSession(language);
      }
      if (!id) return;

      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ event: "followup.ask", question: trimmed }));
      } else {
        await fetch(`${API_URL}/api/sessions/${id}/followup`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: trimmed }),
        });
      }
    },
    [connectSession, language, sessionId]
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
    connected,
    active,
    demoRunning,
    language,
    setLanguage,
    partialText,
    transcript,
    cards,
    researchingTopics,
    followups,
    providerStatus,
    summary,
    error,
    startDemo,
    askFollowUp,
    endSession,
  };
}
