# Implementation Plan: Knowledge Base Manager Screen

**Branch**: `002-knowledge-base-manager` | **Date**: 2026-11-24 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-knowledge-base-manager/spec.md`

## Summary

Replace the sidebar's disabled "Knowledge Base" placeholder button with a working view switch: clicking it swaps the chat pane for a list of every already-indexed document (browse + client-side file-name search), and adds a multi-file upload flow backed by a new streaming batch endpoint that reports real per-file, per-stage progress (including per-chunk detail during embedding) through a modal with one row per file. No database schema changes; the existing single-file `UploadDocument` and `GetDocuments` endpoints are untouched and reused as-is.

## Technical Context

**Language/Version**: Backend: Python 3.12 (FastAPI, SQLAlchemy 2.x async, Alembic). Frontend: TypeScript 5/React 19 via Tauri 2 + Vite.

**Primary Dependencies**: Backend — FastAPI, `httpx` (Ollama client), `pgvector`, `pydantic`/`pydantic-settings` (all already in use; no new backend dependency). Frontend — React, TanStack Query/Router, `motion/react`, `lucide-react`, Tailwind v4 (all already in use; no new frontend dependency — see research.md §4/§6 for why no SSE client library or Tauri dialog plugin is added).

**Storage**: PostgreSQL + pgvector, via the existing `RK_DocumentsTBL`/`RK_ChunksTBL` tables — reused unchanged (see data-model.md). No migration in this feature.

**Testing**: Backend has `pytest`/`pytest-asyncio` available as dev dependencies (CODING-RULES.md §28 requires tests for new business logic) but no existing test suite to extend yet in this project — new tests for this feature establish the first ones, using HTTPX's async client against the FastAPI app per §28. Frontend has no test runner configured; UI behavior is validated manually per `quickstart.md`, consistent with how the existing chat feature was validated.

**Target Platform**: Desktop app (Tauri, built for Windows today) talking to a local-only FastAPI backend (`localhost:8000`, CORS-restricted to the Tauri dev origin) — both already running on the same machine as the user, per this project's on-prem/local-only architecture.

**Project Type**: Desktop app + local web-service backend (existing monorepo structure: `RetrievalAugmentedGenerationClientServiceLayerMSC/` + `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/`).

**Performance Goals**: Per spec.md Success Criteria — document list renders in <1s for a KB of up to a few hundred documents; search filtering is instant (client-side, no network round-trip).

**Constraints**: Multi-file batch processed one file at a time server-side (research.md §2) to keep the progress stream simple and Ollama load predictable; progress delivered via SSE (reusing the existing `AskQuestionStream` pattern), not polling or WebSockets; no file is persisted on failure (matches existing single-file endpoint behavior).

**Scale/Scope**: Single local user, desktop app — not a multi-tenant/concurrent-user system. Two new screens worth of UI (Browse view + upload modal), one new backend endpoint, zero new routes on the frontend router.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` is still the unfilled template (no project-specific principles have been ratified for this repo) — there are no formal constitution gates to evaluate. This repo's two `CODING-RULES.md` files (one per project side) function as its de facto constitution and are treated as such throughout this plan and the artifacts above (research.md, data-model.md, contracts/):

- **No violations identified.** The design reuses existing architecture patterns exactly as documented: Feature Architecture (backend §3 — new work lives inside the existing `DocumentIngestion` feature folder, not a new one), Component Hierarchy (frontend §7 — `ModalController` under `Features/*/Components/`, `SharedComponent` under `Shared/Components/`), TanStack Query Hub (frontend §8 — new frontend service called only from the central hub), Minimal-Change Rule (backend §26 — existing `UploadDocument`/`GetDocuments` endpoints untouched), Existing Code Is the Source of Truth (backend §24 — new batch logic extracted into shared private helpers rather than copy-pasted or rewritten).
- No new dependencies are introduced on either side (see Technical Context above), so there is nothing to justify under a "simplicity"/YAGNI-style gate either.

**Re-checked after Phase 1 design**: still holds — data-model.md introduces no new persisted entities, and the new contract (contracts/document-ingestion-batch-stream-api.md) is additive only.

## Project Structure

### Documentation (this feature)

```text
specs/002-knowledge-base-manager/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md         # Phase 1 output
├── quickstart.md         # Phase 1 output
├── contracts/
│   └── document-ingestion-batch-stream-api.md
└── tasks.md              # Phase 2 output (/speckit-tasks — not created by this command)
```

### Source Code (repository root)

```text
RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/
├── Factories/
│   └── ApplicationRouteFactory.py                          # [MODIFY] add UPLOAD_DOCUMENTS_BATCH_STREAM route constant
└── Features/DocumentIngestion/
    ├── DocumentIngestionController.py                      # [MODIFY] add UploadDocumentsBatchStreamAsynchronous route handler
    ├── Services/
    │   └── DocumentIngestionService.py                      # [MODIFY] extract shared per-file helpers; add batch-streaming method
    ├── Models/
    │   ├── UploadProgressEventDTO.py                        # [NEW]
    │   ├── UploadFileResultDTO.py                            # [NEW]
    │   └── BatchUploadSummaryDTO.py                          # [NEW]
    └── Assertion/
        └── DocumentIngestionAssertion.py                     # [MODIFY] add batch-level assertion (at least one file) — per-file checks reuse existing AssertUploadFile

RetrievalAugmentedGenerationClientServiceLayerMSC/src/
├── Constants/
│   └── TanstackQueryKeysCON.ts                              # [MODIFY] add a documents list query key
├── Models/
│   ├── IngestedDocumentInterfaceModel.ts                     # [NEW]
│   ├── DocumentUploadProgressEventInterfaceModel.ts           # [NEW]
│   ├── DocumentUploadFileResultInterfaceModel.ts              # [NEW]
│   └── DocumentUploadBatchSummaryInterfaceModel.ts             # [NEW]
├── Features/KnowledgeAssistant/
│   ├── KnowledgeAssistantScreenController.tsx                 # [MODIFY] wire the "Knowledge Base" button to a view-mode toggle
│   ├── Components/
│   │   ├── KnowledgeBaseManagerStaticComponent.tsx                   # [NEW] Browse + search view, rendered in place of the chat pane
│   │   └── DocumentUploadModalController.tsx                    # [NEW] per-file progress rows, built on ModalSharedComponent
│   └── Services/
│       └── DocumentIngestionService.ts                           # [NEW] GetDocuments fetch + batch-upload SSE stream consumer
├── Shared/Components/
│   └── ModalSharedComponent.tsx                                # [NEW] trimmed port of the PLM reference pattern (research.md §6)
├── Services/
│   └── TanstackQueryClientService.ts                           # [MODIFY] add the documents-list query hook, following the existing hub pattern
└── Utilities/
    └── ServerSentEventParserUtility.ts                          # [NEW] generic fetch+ReadableStream SSE frame parser (research.md §4)
```

**Structure Decision**: Everything new slots into the existing `DocumentIngestion` backend feature folder and the existing `KnowledgeAssistant` frontend feature folder — no new top-level feature, no new frontend route. This matches the spec's Assumption that the Knowledge Base view is a mode switch within the app's one existing screen, and the backend's own convention of one folder per business capability.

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
<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)
src/
├── models/
├── services/
├── cli/
└── lib/

tests/
├── contract/
├── integration/
└── unit/

# [REMOVE IF UNUSED] Option 2: Web application (when "frontend" + "backend" detected)
backend/
├── src/
│   ├── models/
│   ├── services/
│   └── api/
└── tests/

frontend/
├── src/
│   ├── components/
│   ├── pages/
│   └── services/
└── tests/

# [REMOVE IF UNUSED] Option 3: Mobile + API (when "iOS/Android" detected)
api/
└── [same as backend above]

ios/ or android/
└── [platform-specific structure: feature modules, UI flows, platform tests]
```

**Structure Decision**: [Document the selected structure and reference the real
directories captured above]

## Complexity Tracking

Not applicable — no Constitution Check violations were identified (see above).
