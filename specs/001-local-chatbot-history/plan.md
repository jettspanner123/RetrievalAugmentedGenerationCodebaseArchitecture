# Implementation Plan: Working Local Chatbot with Conversation History

**Branch**: `001-local-chatbot-history` | **Date**: 2026-11-23 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-local-chatbot-history/spec.md`

## Summary

Connect the already-built chat screen (`RetreviaKentro` in the Tauri/React Client) to the
already-built conversation backend (FastAPI `KnowledgeBaseQueryController`/`KnowledgeBaseQueryService`),
point generation at the locally-installed `qwen2.5:3b` Ollama model instead of the currently
misconfigured `qwen2.5vl:7b`, and verify the whole path end-to-end against the real local
PostgreSQL database. No new services, no new database technology, and — per the spec's own
Assumptions — no new persistence schema: `RK_ConversationsTBL`/`RK_MessagesTBL` and the
history-loading logic in `KnowledgeBaseQueryService.AskQuestionAsynchronous` already implement
FR-002/FR-003/FR-004. The remaining work is wiring, configuration, and verification, not design.

## Technical Context

**Language/Version**: Python 3.12 (Orchestrator) · TypeScript 6 / React 19 (Client)

**Primary Dependencies**: FastAPI, SQLAlchemy 2.0 (async), psycopg 3, httpx (Ollama HTTP calls), Pydantic v2 (Orchestrator) · `@tanstack/react-query`, `@tauri-apps/api` (Client)

**Storage**: PostgreSQL 18 (local, on-prem) + pgvector — existing `RK_ConversationsTBL` / `RK_MessagesTBL` tables, no schema changes

**Testing**: pytest + HTTPX (Orchestrator, per its `CODING-RULES.md` §28); manual run-and-verify for the Client (no automated frontend test runner is set up in this project yet — out of scope to add one here)

**Target Platform**: Windows desktop — Tauri-packaged Client and the FastAPI Orchestrator both running as local processes on the same on-prem machine

**Project Type**: Desktop app with a local backend service (existing two-service monorepo: `RetrievalAugmentedGenerationClientServiceLayerMSC` + `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC`)

**Performance Goals**: Reply begins streaming within a few seconds of sending a message (spec SC-001); no throughput/concurrency target — single user, single machine

**Constraints**: Fully on-prem — no external/cloud AI calls (project-wide constraint, re-stated in spec FR-001); Ollama inference is CPU-only on the current dev machine, so the 3B-parameter model is a deliberate fit, not an arbitrary choice

**Scale/Scope**: Single user, single machine, no concurrent-session scaling concerns; conversation count/size is small and unbounded-but-untruncated per spec Assumptions

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` is still the unfilled template (`[PROJECT_NAME] Constitution` with
placeholder principles) — no principles have been ratified for this project yet. There is nothing to
check this plan against, so this gate is **N/A by absence of a constitution**, not a pass obtained by
meeting criteria. Re-evaluated after Phase 1: still N/A, unchanged.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

This feature touches two existing projects in the existing monorepo — no new projects, no new
top-level directories:

```text
RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/   # Backend (FastAPI) — mostly unchanged
├── .env                                                    # CHANGE: GENERATION_MODEL -> qwen2.5:3b
├── Database/Entities/
│   ├── ConversationEntity.py                               # Existing — no change
│   └── MessageEntity.py                                    # Existing — no change
└── Features/KnowledgeBaseQuery/
    ├── KnowledgeBaseQueryController.py                     # Existing — no change expected
    ├── Services/KnowledgeBaseQueryService.py                # Existing — verify only (manual run)
    └── Models/                                              # Existing DTOs — no change expected

RetrievalAugmentedGenerationClientServiceLayerMSC/          # Client (Tauri/React) — primary change
└── src/
    ├── Features/KnowledgeAssistant/
    │   └── Services/KnowledgeBaseQueryService.ts            # CHANGE: mock -> real HTTP calls
    └── Services/TanstackQueryClientService.ts                # CHANGE: hook plumbing if signatures shift
```

**Structure Decision**: Existing two-service structure is reused as-is (see `ARCHITECTURE.md`). No
new service, no new top-level directory, no new database. The only structural addition is a thin
HTTP client inside the Client's existing `KnowledgeBaseQueryService.ts` (currently mock-only) —
everything else in this feature is configuration (`.env`) or verification (running the stack).

## Complexity Tracking

*No constitution gates are in force (see Constitution Check above), so there is nothing to justify
here. No violations were introduced — this plan adds zero new services, zero new projects, and
zero new persistence technology.*
