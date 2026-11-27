# Wireframe & Monochrome Design System

## Design Tokens (Strictly Monochrome)

- **Backgrounds**: `#FFFFFF` (primary surface), `#F7F7F7` (panel surface), `#EFEFEF` (subtle hover/badge)
- **Text**: `#0A0A0A` (primary ink), `#525252` (secondary ink), `#737373` (muted metadata)
- **Borders**: `#E5E5E5` (hairline), `#171717` (active/focus border)
- **Accents**: `#0A0A0A` (primary CTA), `#FFFFFF` (button text) — **no gradients, no bright colors**.

## Live Session Wireframe (3-Panel Desktop-First Layout)

```text
+-----------------------------------------------------------------------------------+
| REGENT / Speaker Assistant   [Mode: Demo]  [Language: en-IN]   [End Session]      |
+------------------------+------------------------------+---------------------------+
| 1. LIVE CONVERSATION   | 2. KNOWLEDGE CARDS           | 3. FOLLOW-UP ASSISTANT    |
|                        |                              |                           |
| [Start Demo] [Pause]   | [Vector Embeddings] [demo]   | Ask about the lecture     |
|                        | Why: Unfamiliar concept      | without interrupting it.  |
| 00:04  "Today we will  | Explanation: ...             |                           |
| understand vector      | Example: "Car" & "Automobile"| [History of Q&A]          |
| embeddings..."         | Sources: Demo Reference      |                           |
|                        |                              |                           |
| [Transcript streams]   | [Vector Databases] [demo]    | [Ask a follow-up...] [Go] |
+------------------------+------------------------------+---------------------------+
| Consent-based session · In-memory only · Provider status: Gemini (not set)        |
+-----------------------------------------------------------------------------------+
```

## Screens

1. **Live Session** (`/` in Milestone 1) — Primary 3-panel workspace.
2. **Welcome / Session Setup / Summary / Settings** — Layered cleanly in Milestone 2 while keeping `/` immediately usable.
