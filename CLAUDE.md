# CLAUDE.md

Read [`CONTEXT.md`](./CONTEXT.md) and [`ARCHITECTURE.md`](./ARCHITECTURE.md) first, then [`AGENTS.md`](./AGENTS.md) for full operating instructions — everything there applies to Claude Code in this repo. This file is the Claude-specific entry point; it doesn't repeat what's already said there.

This repo currently holds one *ruled* project and one *unruled* one:

- `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/` (backend, FastAPI/Python) → read `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md` in full before writing or editing anything there.
- `RetrievalAugmentedGenerationClientServiceLayerMSC/` (frontend, Tauri/React/TypeScript) → **do not modify** unless a task explicitly scopes work here. It has no coding rules yet because it isn't being built yet.

## Conflicts and ambiguity: always ask the user

Whenever a rule in `CODING-RULES.md` conflicts with general best practice, with `AGENTS.md`, or with anything else — or a situation isn't clearly covered — stop and ask the user which way to go. This is the standing resolution mechanism and overrides any automatic precedence or assumption-tolerance language written inside `CODING-RULES.md` itself.
