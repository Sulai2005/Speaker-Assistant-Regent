"use client";

import { useCallback, useEffect, useRef, useState } from "react";

export type MicTarget = "idle" | "lecture" | "followup";

interface SpeechRecognitionAlternativeLike {
  transcript: string;
}

interface SpeechRecognitionResultLike {
  isFinal: boolean;
  0: SpeechRecognitionAlternativeLike;
}

interface SpeechRecognitionEventLike {
  resultIndex: number;
  results: ArrayLike<SpeechRecognitionResultLike>;
}

interface SpeechRecognitionErrorEventLike {
  error: string;
}

interface SpeechRecognitionInstance {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: ((event: SpeechRecognitionErrorEventLike) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type SpeechRecognitionCtor = new () => SpeechRecognitionInstance;

interface UseSpeechRecognitionOptions {
  language: string;
  onLecturePartial: (segmentId: string, text: string) => void;
  onLectureFinal: (segmentId: string, text: string) => void;
  onFollowUpFinal: (text: string) => void;
}

const MAX_RETRIES = 25;

export function useSpeechRecognition({
  language,
  onLecturePartial,
  onLectureFinal,
  onFollowUpFinal,
}: UseSpeechRecognitionOptions) {
  const [supported, setSupported] = useState(false);
  const [micTarget, setMicTarget] = useState<MicTarget>("idle");
  const [reconnecting, setReconnecting] = useState(false);
  const [speechError, setSpeechError] = useState<string | null>(null);

  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null);
  const intentionalStopRef = useRef(false);
  const targetRef = useRef<MicTarget>("idle");
  const resumeLectureAfterFollowUpRef = useRef(false);
  const retriesRef = useRef(0);
  const segCounterRef = useRef(0);
  const lastFlushedWordsRef = useRef(0);
  const lastFlushTimeRef = useRef(0);

  useEffect(() => {
    const win = window as unknown as {
      SpeechRecognition?: SpeechRecognitionCtor;
      webkitSpeechRecognition?: SpeechRecognitionCtor;
    };
    setSupported(Boolean(win.SpeechRecognition || win.webkitSpeechRecognition));
  }, []);

  const stopAll = useCallback(() => {
    intentionalStopRef.current = true;
    resumeLectureAfterFollowUpRef.current = false;
    targetRef.current = "idle";
    setMicTarget("idle");
    setReconnecting(false);
    try {
      recognitionRef.current?.stop();
    } catch {
      // Ignore if already stopped
    }
    recognitionRef.current = null;
  }, []);

  const startRecognition = useCallback(
    (target: "lecture" | "followup") => {
      const win = window as unknown as {
        SpeechRecognition?: SpeechRecognitionCtor;
        webkitSpeechRecognition?: SpeechRecognitionCtor;
      };
      const Ctor = win.SpeechRecognition || win.webkitSpeechRecognition;
      if (!Ctor) {
        setSpeechError(
          "Browser speech recognition is unavailable. Use Chrome or Edge, or run Demo Mode."
        );
        return;
      }

      if (recognitionRef.current) {
        intentionalStopRef.current = true;
        try {
          recognitionRef.current.stop();
        } catch {
          // Ignore
        }
      }

      setSpeechError(null);
      intentionalStopRef.current = false;
      targetRef.current = target;
      setMicTarget(target);

      const rec = new Ctor();
      rec.lang = language;
      rec.continuous = target === "lecture";
      rec.interimResults = true;

      rec.onresult = (event) => {
        retriesRef.current = 0;
        setReconnecting(false);

        let interim = "";
        for (let i = event.resultIndex; i < event.results.length; i += 1) {
          const result = event.results[i];
          const text = result[0]?.transcript?.trim() ?? "";
          if (!text) continue;

          if (result.isFinal) {
            if (targetRef.current === "followup") {
              onFollowUpFinal(text);
              intentionalStopRef.current = true;
              try {
                rec.stop();
              } catch {
                // Ignore
              }
            } else {
              const words = text.split(/\s+/).filter(Boolean);
              const remaining = words.slice(lastFlushedWordsRef.current).join(" ").trim();
              lastFlushedWordsRef.current = 0;
              lastFlushTimeRef.current = Date.now();
              if (remaining) {
                segCounterRef.current += 1;
                const segId = `live-${Date.now()}-${segCounterRef.current}`;
                onLectureFinal(segId, remaining);
              }
            }
          } else {
            interim += (interim ? " " : "") + text;
          }
        }

        if (interim && targetRef.current === "lecture") {
          onLecturePartial(`partial-${segCounterRef.current + 1}`, interim);

          const now = Date.now();
          const words = interim.split(/\s+/).filter(Boolean);
          const newWordCount = words.length - lastFlushedWordsRef.current;

          // Promote only unseen tail words every >=8s when >=10 new words are spoken
          if (newWordCount >= 10 && now - lastFlushTimeRef.current >= 8000) {
            const unseenTail = words.slice(lastFlushedWordsRef.current).join(" ").trim();
            if (unseenTail) {
              segCounterRef.current += 1;
              const segId = `live-chk-${now}-${segCounterRef.current}`;
              lastFlushedWordsRef.current = words.length;
              lastFlushTimeRef.current = now;
              onLectureFinal(segId, unseenTail);
            }
          }
        }
      };

      rec.onerror = (event) => {
        const code = event.error;
        if (code === "not-allowed" || code === "service-not-allowed") {
          setSpeechError("Microphone permission denied. Please allow mic access in browser settings.");
          stopAll();
        } else if (code === "language-not-supported") {
          setSpeechError(`Selected language (${language}) is not supported by this browser.`);
          stopAll();
        } else if (code === "network") {
          setSpeechError("Speech recognition network error. Check connection or switch to Demo Mode.");
        } else if (code !== "aborted" && code !== "no-speech") {
          setSpeechError(`Speech recognition error: ${code}`);
        }
      };

      rec.onend = () => {
        if (target === "followup") {
          const shouldResume = resumeLectureAfterFollowUpRef.current;
          resumeLectureAfterFollowUpRef.current = false;
          if (shouldResume) {
            startRecognition("lecture");
          } else {
            targetRef.current = "idle";
            setMicTarget("idle");
          }
          return;
        }

        if (!intentionalStopRef.current && targetRef.current === "lecture") {
          if (retriesRef.current < MAX_RETRIES) {
            retriesRef.current += 1;
            setReconnecting(true);
            setTimeout(() => {
              if (!intentionalStopRef.current && targetRef.current === "lecture") {
                startRecognition("lecture");
              }
            }, 600);
          } else {
            setReconnecting(false);
            targetRef.current = "idle";
            setMicTarget("idle");
            setSpeechError("Microphone disconnected after retries. Click Start Listening to resume.");
          }
        }
      };

      recognitionRef.current = rec;
      try {
        rec.start();
      } catch {
        setSpeechError("Could not start microphone recognition.");
        stopAll();
      }
    },
    [language, onFollowUpFinal, onLectureFinal, onLecturePartial, stopAll]
  );

  const startLectureMic = useCallback(() => {
    retriesRef.current = 0;
    startRecognition("lecture");
  }, [startRecognition]);

  const startFollowUpMic = useCallback(() => {
    // Single-controller handoff: pause lecture recognition while follow-up listens
    resumeLectureAfterFollowUpRef.current = targetRef.current === "lecture";
    startRecognition("followup");
  }, [startRecognition]);

  useEffect(() => {
    return () => {
      stopAll();
    };
  }, [stopAll]);

  return {
    supported,
    micTarget,
    reconnecting,
    speechError,
    startLectureMic,
    startFollowUpMic,
    stopAll,
  };
}
