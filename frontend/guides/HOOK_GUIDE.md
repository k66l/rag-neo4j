# HOOK GUIDE

## Philosophy
Hooks encapsulate stateful logic so components stay declarative. Each hook exposes:
1. The current state snapshot (prompt, loading flags, answer payload).
2. Scoped callbacks for mutations (`setPrompt`, `runQuery`).
3. Predictable side effects with console validation logs.

## Naming & Location
- Hooks live in `src/hooks` and start with `use`.
- Prefer a single export per file.
- Signature pattern: `(inputs) => { state, actions }`.

## useRagSession
- Manages prompt text, loading/error flags, and the latest `RagResponse`.
- Wraps API access through `ragClient`; payloads include the active retrieval mode.
- Emits validation logs showing character counts or fallback usage to keep demos self-explanatory.
- Provides a graceful fallback answer when the backend is unreachable so the UI remains populated.

## Adding Hooks
- Keep hooks pure—avoid direct DOM access.
- Document input expectations at the top of the file.
- Offer a reset or escape hatch if the hook manages multi-step flows.
