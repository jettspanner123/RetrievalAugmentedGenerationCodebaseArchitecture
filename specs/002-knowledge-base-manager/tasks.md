---

description: "Task list template for feature implementation"
---

# Tasks: Knowledge Base Manager Screen

**Input**: Design documents from `/specs/002-knowledge-base-manager/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/document-ingestion-batch-stream-api.md, quickstart.md (all present)

**Tests**: Not requested as TDD for this feature (spec did not ask for test-first); one non-blocking backend test task is included in the Polish phase per this repo's own `CODING-RULES.md` §28 ("New business logic should have corresponding pytest tests").

**Organization**: Tasks are grouped by user story (US1 = Browse, US2 = Batch upload with real-time progress, US3 = Search) per `spec.md`'s priorities (US1/US2 = P1, US3 = P2).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to
- File paths below are relative to the repo root

## Phase 1: Setup

**Purpose**: Shared type definitions with no behavior of their own — safe to create before any story's logic exists.

- [X] T001 [P] Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Models/IngestedDocumentInterfaceModel.ts` mirroring the backend's existing `IngestedDocumentDTO` (per data-model.md): `id` (string/UUID), `fileName` (string), `fileExtension` (string), `fileSize` (number, bytes), `mimeType` (string), `contentHash` (string), `status` (string), `storagePath` (string | null), `chunkCount` (number), `createdAt` (string, ISO datetime) — one definition per file, camelCase fields per `CODING-RULES.md` §6.4.
- [X] T002 [P] Add a `KNOWLEDGE_BASE_DOCUMENTS` query key constant to `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Constants/TanstackQueryKeysCON.ts`, following the existing constants' naming/array-literal pattern already used for `KNOWLEDGE_BASE_CONVERSATIONS`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: The view-switch container that all three user stories render into. No story's UI can be verified without this existing first.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T003 In `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/KnowledgeAssistantScreenController.tsx`, replace the disabled "Knowledge Base" placeholder button (currently at the location noted in that file's own comment, around the `BookOpen` icon button) with a working control that toggles a local `viewMode: 'chat' | 'knowledgeBase'` state. When `viewMode === 'knowledgeBase'`, render the new `KnowledgeBaseManagerStaticComponent` (T004) in place of the messages/input-bar region instead of unmounting the controller itself, so existing chat state (`messages`, `draftMessage`, `conversationId`) is preserved untouched when the user switches back (spec.md Acceptance Scenario US1.3).
- [X] T004 Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/Components/KnowledgeBaseManagerStaticComponent.tsx` as an empty-bodied functional component (header area + content area placeholders only) that T003 renders — US1 fills the content area with the document list, US3 adds the search input to the header area.

**Checkpoint**: Clicking "Knowledge Base" now shows an empty container in place of the chat pane, and clicking back restores the chat exactly as it was.

---

## Phase 3: User Story 1 - Browse the indexed knowledge base (Priority: P1) 🎯 MVP

**Goal**: Every already-ingested document is listed as soon as the Knowledge Base view opens.

**Independent Test**: Click "Knowledge Base" with at least one previously-ingested document in the database; confirm it appears in the list with correct metadata.

### Implementation for User Story 1

- [X] T005 [US1] Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/Services/DocumentIngestionService.ts` with a `getDocuments(): Promise<IngestedDocumentInterfaceModel[]>` method that calls the existing (unmodified) `GET /Api/V1/DocumentIngestion/GetDocuments`, following the exact `unwrapResponse<T>`/`ApiResponseEnvelope<T>` pattern already used in `Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService.ts`, mapping the PascalCase wire fields to the camelCase fields defined in T001.
- [X] T006 [US1] Add a `useDocumentsQuery()` hook to the `knowledgeAssistant` (or a new `knowledgeBase`) namespace in `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Services/TanstackQueryClientService.ts`, calling `DocumentIngestionService.current.getDocuments()` and keyed by `TanstackQueryKeysCON.KNOWLEDGE_BASE_DOCUMENTS` (T002), per the existing hub pattern (`CODING-RULES.md` §8) — feature services are called only from this hub, never directly from a component.
- [X] T007 [US1] In `KnowledgeBaseManagerStaticComponent.tsx` (T004), call `useDocumentsQuery()` and render its content area as a list of documents (file name, file type/extension, file size, status, chunk count, date added — FR-002), showing an explicit empty-state message instead of a blank list when the result array has zero items (Acceptance Scenario US1.2).

**Checkpoint**: User Story 1 is fully functional and independently testable per `quickstart.md` §1.

---

## Phase 4: User Story 2 - Add new files to the knowledge base (Priority: P1)

**Goal**: Select one or more files, upload them as a single batch, and watch each file's own live stage progress in a modal; finished files appear in the Browse list immediately.

**Independent Test**: Select 2-3 supported files at once, upload, watch per-file progress update independently, and confirm every file appears in the Browse list afterward with a non-zero chunk count (`quickstart.md` §2).

### Backend Implementation for User Story 2

- [X] T008 [P] [US2] Create `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Features/DocumentIngestion/Models/UploadProgressEventDTO.py`: Pydantic DTO with `FileIndex: int`, `FileName: str`, `Stage: str` (one of `"Queued" | "Uploading" | "Parsing" | "Chunking" | "Embedding" | "Saving"` per data-model.md — enforce via a `Literal` type or validator), `CurrentChunk: int | None = None`, `TotalChunks: int | None = None` (populated only during `"Embedding"`, per data-model.md).
- [X] T009 [P] [US2] Create `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Features/DocumentIngestion/Models/UploadFileResultDTO.py`: Pydantic DTO with `FileIndex: int`, `FileName: str`, `Status: str` (one of `"Completed" | "Duplicate" | "Failed"` per data-model.md), `Document: IngestedDocumentDTO | None = None` (present when `Status` is `Completed`/`Duplicate`), `ChunksCreated: int = 0`, `ErrorMessage: str | None = None` (present only when `Status` is `Failed`).
- [X] T010 [P] [US2] Create `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Features/DocumentIngestion/Models/BatchUploadSummaryDTO.py`: Pydantic DTO with `TotalFiles: int`, `SucceededCount: int`, `DuplicateCount: int`, `FailedCount: int`.
- [X] T011 [US2] Add an `UPLOAD_DOCUMENTS_BATCH_STREAM: str = "/Api/V1/DocumentIngestion/UploadDocumentsBatchStream"` constant to the `DocumentIngestionRoutes` class in `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Factories/ApplicationRouteFactory.py`.
- [X] T012 [US2] Add `AssertAtLeastOneFile(self, files: list[UploadFile] | None) -> None` to `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Features/DocumentIngestion/Assertion/DocumentIngestionAssertion.py`, raising `ValidationException(["At least one file must be uploaded via multipart form-data."])` when `files` is `None` or empty — per-file checks continue to reuse the existing `AssertUploadFile`.
- [X] T013 [US2] In `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Features/DocumentIngestion/Services/DocumentIngestionService.py`, extract the existing `UploadDocumentAsynchronous` method's parse/chunk/embed/persist steps into small private helpers (e.g. `_ParseAndChunkAsynchronous`, `_PersistDocumentAndChunksAsynchronous`) **without changing `UploadDocumentAsynchronous`'s existing signature, behavior, or callers** (research.md §3 / plan.md Minimal-Change constraint) — these helpers are what the new batch method in T014 reuses.
- [X] T014 [US2] In the same service file, implement `async def UploadDocumentsBatchStreamAsynchronous(self, files: list[UploadFile]) -> AsyncGenerator[str, None]`: for each file in order (sequential, not concurrent — research.md §2), yield SSE-framed `UploadProgressEventDTO` events as it moves through `Uploading → Parsing → Chunking → Embedding → Saving` (with `CurrentChunk`/`TotalChunks` populated on each embedding call, reusing the existing one-call-per-chunk Ollama embedding loop), short-circuit to `Duplicate` immediately after the content-hash check (matching the existing single-file endpoint's own duplicate-detection order — contracts/document-ingestion-batch-stream-api.md "State transitions"), yield one `UploadFileResultDTO` per file on completion/duplicate/failure (continuing to the next file on any single file's failure, with no partial rows persisted — same cleanup-on-failure behavior as the existing endpoint), and finally yield one `BatchUploadSummaryDTO` followed by the `data: [DONE]\n\n` terminator, exactly matching the event sequence in `contracts/document-ingestion-batch-stream-api.md`.
- [X] T015 [US2] Add `UploadDocumentsBatchStreamAsynchronous` route handler to `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Features/DocumentIngestion/DocumentIngestionController.py`, registered at `ApplicationRouteFactory.DocumentIngestionRoutes.UPLOAD_DOCUMENTS_BATCH_STREAM` (T011) via `self.Router.add_api_route(..., methods=["POST"])`. The handler MUST call `DocumentIngestionAssertion.Current().AssertAtLeastOneFile(files)` (T012) **inside a try/except that returns the normal `APIResponse[...].Failed(...)` 400 envelope on `ValidationException`**, before constructing the `StreamingResponse` — this is a deliberate correction of the gap found in the existing `AskQuestionStreamAsynchronous` endpoint during this session's repo audit (that endpoint has no such guard). On success, return `StreamingResponse(generator, media_type="text/event-stream", headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"})` matching `AskQuestionStreamAsynchronous`'s existing headers.

### Frontend Implementation for User Story 2

- [X] T016 [P] [US2] Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Models/DocumentUploadProgressEventInterfaceModel.ts`, `DocumentUploadFileResultInterfaceModel.ts`, and `DocumentUploadBatchSummaryInterfaceModel.ts` (one definition per file, per `CODING-RULES.md` §6.4), camelCase mirrors of T008/T009/T010's fields, with `stage`/`status` typed as string union literals matching the enum values quoted in those tasks.
- [X] T017 [P] [US2] Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Utilities/ServerSentEventParserUtility.ts`: a generic helper that takes a `Response` whose `body` is a `ReadableStream`, reads it incrementally via `getReader()`/`TextDecoder`, splits on blank-line-terminated frames, and yields `{ event: string; data: string }` pairs (parsing `event:`/`data:` lines) — reusable for any future SSE-over-POST endpoint, not just this one (research.md §4).
- [X] T018 [P] [US2] Port a trimmed copy of PLM's `Shared/Components/ModalSharedComponent.tsx` into `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Shared/Components/ModalSharedComponent.tsx`, keeping only: `isOpen`, `onClose`, `title`, `children`, `footer` props and the portal/backdrop-blur/`motion/react` slide-up animation — drop `sizeMode`/`heightMode`/`headerActionsMobileRow`/multi-breakpoint variants this project has no use for yet (research.md §6).
- [X] T019 [US2] Add an `uploadDocumentsBatchStream(files: File[], onEvent: (frame) => void): Promise<void>` method to the frontend `DocumentIngestionService.ts` (T005): builds `FormData` with all selected files, `fetch(..., { method: 'POST', body: formData })` against the new route, and drives `ServerSentEventParserUtility` (T017) to parse each frame's `event`/`data` into the typed models from T016, invoking `onEvent` per frame.
- [X] T020 [US2] Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/Components/DocumentUploadModalController.tsx`: a file input (`<input type="file" multiple accept="...">` restricted to the extensions listed in FR-004) that, on selection, opens `ModalSharedComponent` (T018) and renders one row per selected file keyed by `FileIndex` (not array position — contract's Client Contract rule), each row showing its current `stage` (and `currentChunk`/`totalChunks` while `stage === 'Embedding'`) and, once terminal, a success/duplicate/error state per `status` — driven by `uploadDocumentsBatchStream` (T019). The modal is not dismissible while any row is non-terminal (FR-007).
- [X] T021 [US2] On each `fileComplete` event with `status` `Completed` or `Duplicate`, update the TanStack Query cache for `TanstackQueryKeysCON.KNOWLEDGE_BASE_DOCUMENTS` (T006) — either by invalidating it or appending the event's `document` directly — so the file appears in the Browse list immediately, without a manual refresh (FR-008) and without waiting for `batchComplete`.
- [X] T022 [US2] Wire a button in `KnowledgeBaseManagerStaticComponent.tsx` (T004/T007) that opens `DocumentUploadModalController` (T020), and disable that button whenever a batch upload is already in progress (Edge Case: a second batch cannot start until the first finishes).

**Checkpoint**: User Stories 1 AND 2 both work independently per `quickstart.md` §1-2.

---

## Phase 5: User Story 3 - Search indexed files (Priority: P2)

**Goal**: Narrow the Browse list by typing part of a file name.

**Independent Test**: With several files indexed, type a partial file name into the search box and confirm only matching files remain visible, with the full list restored when cleared.

### Implementation for User Story 3

- [X] T023 [US3] Add a controlled search `<input>` to `KnowledgeBaseManagerStaticComponent.tsx`'s header area (T004), holding its value in local component state.
- [X] T024 [US3] Filter the document list rendered in T007 by a case-insensitive substring match of the search value against each document's `fileName`, entirely client-side against the already-fetched `useDocumentsQuery()` result (no network request per keystroke — FR-011) — show a "no files match" message when the filtered list is empty but the search value is non-blank.

**Checkpoint**: All three user stories are independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T025 [P] Add a `pytest`/`pytest-asyncio` test (HTTPX async client against the FastAPI app, per `CODING-RULES.md` §28) for the new batch endpoint in the Orchestrator project's existing test conventions, covering: (a) one supported file succeeds end-to-end, (b) one unsupported file in the same batch is rejected while a second, valid file in that batch still completes, (c) re-uploading an already-ingested file's exact bytes in a batch reports `Duplicate` rather than creating a second row.
- [X] T026 Run Ruff and the type checker on all modified/new backend files, and `tsc`/ESLint on all modified/new frontend files (`CODING-RULES.md` §29) — do not report either side as "verified" without actually running these.
- [X] T027 Run the full `quickstart.md` validation end-to-end (all 3 user stories plus the Ollama-down and unsupported-file-type edge cases) and record which steps passed.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately.
- **Foundational (Phase 2)**: Depends on Setup (T001's model type is referenced nowhere in Phase 2, but both are quick/independent — no hard ordering between them). **Blocks all user stories.**
- **User Story 1 (Phase 3)**: Depends on Foundational (needs T004's container to render into).
- **User Story 2 (Phase 4)**: Depends on Foundational (needs T004's container for the upload button) and on **T006** from User Story 1 (its cache-update task, T021, invalidates/appends to US1's query) — backend tasks T008-T015 have no dependency on US1 at all and can start in parallel with Phase 3.
- **User Story 3 (Phase 5)**: Depends on User Story 1 being complete (T007's rendered list is what it filters) — not on User Story 2.
- **Polish (Phase 6)**: Depends on all three user stories being complete.

### Parallel Opportunities

- T001 and T002 (Setup) in parallel.
- T008, T009, T010 (backend DTOs) in parallel.
- T016, T017, T018 (frontend models/utility/shared component) in parallel, and in parallel with the backend tasks T008-T015, since neither side blocks the other until T019 needs the new route to exist.
- T025 and T026 (Polish) in parallel.

---

## Parallel Example: User Story 2 backend DTOs

```bash
Task: "Create UploadProgressEventDTO.py per data-model.md Stage enum"
Task: "Create UploadFileResultDTO.py per data-model.md Status enum"
Task: "Create BatchUploadSummaryDTO.py per data-model.md counts"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) + Phase 2 (Foundational).
2. Complete Phase 3 (User Story 1 — Browse).
3. **STOP and VALIDATE** against `quickstart.md` §1 before adding upload or search.

### Incremental Delivery

1. Setup + Foundational → an empty Knowledge Base view exists.
2. User Story 1 → Browse works → demoable MVP.
3. User Story 2 → batch upload with live progress works → the feature's core value is delivered.
4. User Story 3 → search works → feature complete per spec.md.
5. Polish → tests, lint/type-check, full quickstart pass.

## Notes

- 27 tasks total. No story's tasks modify a file another story's tasks also modify, except `KnowledgeBaseManagerStaticComponent.tsx` (T004/T007/T022/T023/T024) and `TanstackQueryClientService.ts`/`DocumentIngestionService.ts` (shared hub files touched by both US1 and US2) — those are called out as sequential (no `[P]`) specifically where a later task edits a file an earlier task in a different story already created.
- Commit after each task or logical group; verify each story's checkpoint before starting the next.
