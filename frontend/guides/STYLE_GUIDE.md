# STYLE GUIDE

## Code Style
- **Readability first**: descriptive naming (`retrievalMode`) over abbreviations.
- **Prompt-ready comments**: only narrate non-obvious logic (e.g., why a fetch occurs) so files read like a demo walkthrough.
- **Functional composition**: keep React components pure; side-effects stay inside hooks or services.
- **Validation logs**: every network request emits a concise `console.info`/`console.warn` for traceability.

## Naming Conventions
- Components use `PascalCase` (`ResultPanel`).
- Hooks use `useCamelCase` (`useRagSession`).
- Files mirror their default export names.
- Demo helper constants nearby are suffixed with `Demo` when applicable.

## UI Principles (Light Minimalism)
- Light background (#f6f7fb) with white cards framed by subtle borders (#e2e6f0).
- Rounded corners (12–16px) and gentle drop shadows for depth without distraction.
- Typographic hierarchy via Space Grotesk, weight 600 for titles, 400 elsewhere.
- Interactions rely on focus outlines and opacity shifts—no dramatic gradients or animations.
