# AGENTS.md

Read [`CONTEXT.md`](./CONTEXT.md) and [`ARCHITECTURE.md`](./ARCHITECTURE.md) before doing anything else in this repository — they explain what this project is, who it's for, and how it's shaped. This file covers how an agent should operate inside it.

## Layout

```text
RetrievalAugmentedGenerationCodebaseArchitecture/
├── CONTEXT.md
├── ARCHITECTURE.md
├── AGENTS.md                                                  (this file)
├── CLAUDE.md
├── RetrievalAugmentedGenerationClientServiceLayerMSC/         (Tauri + React + TypeScript)
└── RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/   (FastAPI / Python)
    └── CODING-RULES.md                                        (binding rules for this folder only)
```

## Before touching any code

1. Identify which service the task belongs to.
2. If it's the Orchestrator: read the **entire** `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md` file first — not a summary, the whole thing — and follow it exactly. It governs naming, file layout, typing, the Singleton/Assertion/Validator patterns, the `APIResponse` envelope, routing, database conventions, and more.
3. If it's the Client: **do not make changes** unless the task explicitly scopes work there. It is currently an untouched default Tauri scaffold and has no coding rules of its own yet — that's deliberate, not an oversight.

## Conflicts and ambiguity: always ask the user

Whenever a rule conflicts with another rule, with general best practice, or with anything else — or a situation isn't clearly covered — stop and ask the user which way to go. This overrides any automatic precedence or assumption-tolerance language written inside `CODING-RULES.md` itself (including its own Rule Precedence and Agent Assumption Policy sections). Those sections don't get to resolve anything on their own here; the user decides every time.

## Operating principles

- This project runs fully on-prem: no external LLM/embedding/reranking APIs, no cloud services. Don't introduce one, even "just for testing," without explicit approval.
- No authentication exists yet, by explicit decision — don't add auth scaffolding unprompted.
- Kafka and Redis/ARQ are deferred — don't start building them because they're mentioned in `ARCHITECTURE.md`'s "later" column.
- Models (generation/embedding/reranking) are environment-driven configuration, not hardcoded — see `ARCHITECTURE.md`'s model-tiering table before referencing a model name anywhere.
- Never invent a class, endpoint, table, package, model name, or config value that isn't already established in the repo or explicitly requested. If something's missing, say so and ask — don't guess.
- Prefer the smallest change that satisfies the task. Don't refactor, rename, or reformat things the task didn't ask about.

## Where to look for more

- `CONTEXT.md` — product context, scope, non-goals.
- `ARCHITECTURE.md` — services, data flow, storage, model tiering.
- `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md` — binding backend coding rules.
- `CLAUDE.md` — Claude-specific entry point (same guidance, formatted for Claude Code).
