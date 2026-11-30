"use client";

import { useState } from "react";
import { AssistantPanel } from "@/components/assistant/AssistantPanel";
import { KnowledgePanel } from "@/components/knowledge/KnowledgePanel";
import { TopBar } from "@/components/layout/TopBar";
import { SettingsScreen } from "@/components/screens/SettingsScreen";
import { SetupScreen } from "@/components/screens/SetupScreen";
import { SummaryScreen } from "@/components/screens/SummaryScreen";
import { WelcomeScreen } from "@/components/screens/WelcomeScreen";
import { TranscriptPanel } from "@/components/transcript/TranscriptPanel";
import { useSessionSocket } from "@/hooks/useSessionSocket";
import { useSpeechRecognition } from "@/hooks/useSpeechRecognition";
import type { ScreenName, SessionMode } from "@/types/session";

export default function HomePage() {
  const [screen, setScreen] = useState<ScreenName>("welcome");
  const [sessionTitle, setSessionTitle] = useState("Live Lecture Session");
  const [setupMode, setSetupMode] = useState<SessionMode>("live");

  const {
    mode,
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
  } = useSessionSocket();

  const {
    supported: speechSupported,
    micTarget,
    reconnecting,
    speechError,
    startLectureMic,
    startFollowUpMic,
    stopAll: stopMic,
  } = useSpeechRecognition({
    language,
    onLecturePartial: sendPartialTranscript,
    onLectureFinal: sendFinalTranscript,
    onFollowUpFinal: (q) => {
      void askFollowUp(q);
    },
  });

  const handleStartDemoFlow = async () => {
    stopMic();
    setScreen("live");
    await connectSession("demo", language, sessionTitle);
    await startDemo();
  };

  const handleLaunchLive = async () => {
    const id = await connectSession("live", language, sessionTitle);
    if (id) {
      setScreen("live");
      startLectureMic();
    }
  };

  const handleEndSession = async () => {
    stopMic();
    await endSession();
    setScreen("summary");
  };

  const activeBanner = error || speechError;

  return (
    <div className="flex min-h-screen flex-col bg-[var(--bg-primary)]">
      <TopBar
        mode={mode}
        connected={connected}
        active={active}
        language={language}
        onLanguageChange={setLanguage}
        onOpenSettings={() => setScreen("settings")}
        onOpenWelcome={() => {
          if (!active) setScreen("welcome");
        }}
        onEndSession={handleEndSession}
      />

      {activeBanner && (
        <div className="border-b border-[var(--border-active)] bg-[var(--bg-surface)] px-6 py-2 text-xs text-[var(--ink-primary)]">
          {activeBanner}
        </div>
      )}

      {screen === "welcome" && (
        <WelcomeScreen
          onStartDemo={handleStartDemoFlow}
          onStartLiveSetup={() => setScreen("setup")}
          onOpenSettings={() => setScreen("settings")}
        />
      )}

      {screen === "setup" && (
        <SetupScreen
          title={sessionTitle}
          onTitleChange={setSessionTitle}
          selectedMode={setupMode}
          onModeChange={setSetupMode}
          language={language}
          onLanguageChange={setLanguage}
          speechSupported={speechSupported}
          providerStatus={providerStatus}
          onLaunchLive={handleLaunchLive}
          onLaunchDemo={handleStartDemoFlow}
          onBack={() => setScreen("welcome")}
        />
      )}

      {screen === "live" && (
        <main className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-12">
          <div className="min-h-0 lg:col-span-3">
            <TranscriptPanel
              mode={mode}
              language={language}
              currentTopic={currentTopic}
              elapsedSeconds={elapsedSeconds}
              transcript={transcript}
              partialText={partialText}
              demoRunning={demoRunning}
              micTarget={micTarget}
              reconnecting={reconnecting}
              speechSupported={speechSupported}
              onStartDemo={startDemo}
              onStartMic={startLectureMic}
              onStopMic={stopMic}
            />
          </div>
          <div className="min-h-0 lg:col-span-6">
            <KnowledgePanel cards={cards} researchingTopics={researchingTopics} />
          </div>
          <div className="min-h-0 lg:col-span-3">
            <AssistantPanel
              followups={followups}
              micTarget={micTarget}
              speechSupported={speechSupported}
              onAsk={askFollowUp}
              onStartVoiceFollowUp={startFollowUpMic}
            />
          </div>
        </main>
      )}

      {screen === "summary" && (
        <SummaryScreen
          summary={summary}
          cards={cards}
          followups={followups}
          onNewSession={() => setScreen("welcome")}
        />
      )}

      {screen === "settings" && (
        <SettingsScreen
          language={language}
          onLanguageChange={setLanguage}
          providerStatus={providerStatus}
          onRefreshStatus={refreshProviderStatus}
          onUpdateProvider={updateProviderSelection}
          onBack={() => setScreen(active ? "live" : "welcome")}
        />
      )}

      <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-[var(--border-hairline)] bg-[var(--bg-primary)] px-6 py-2.5 text-[11px] text-[var(--ink-muted)]">
        <span>Consent-based session · In-memory state only</span>
        <span>
          LLM: {providerStatus?.providers.llm.status ?? "key not set"} · Search:{" "}
          {providerStatus?.providers.search.status ?? "key not set"} (Wikipedia fallback)
        </span>
      </footer>
    </div>
  );
}
