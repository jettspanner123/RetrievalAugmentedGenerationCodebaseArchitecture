# Research: Knowledge Base Manager Screen

All items below were resolved either from the user's answers to the spec questionnaire or by reading the existing codebase directly (no external research was needed — every decision has a concrete precedent already in this repo).

## 1. How should "real-time, per-file" upload progress be delivered?

- **Decision**: A new backend endpoint streams progress over Server-Sent Events (SSE), the same mechanism the chat feature already uses for `AskQuestionStream`. Each file moves through named stages (`Uploading` → `Parsing` → `Chunking` → `Embedding` → `Saved`/`Duplicate`/`Failed`), and while a file is in the `Embedding` stage, extra fields report which chunk is currently being embedded out of the total, so the user sees fine-grained motion during the slowest part of ingestion.
- **Rationale**: The user's answer to Question 1 was "a mixture of option B and C" (staged progress + per-chunk streaming detail). This repo already has a proven SSE implementation (`KnowledgeBaseQueryController.AskQuestionStreamAsynchronous` → `StreamingResponse(..., media_type="text/event-stream")`), so reusing that exact pattern for uploads is both the cheapest and the most consistent option — no new library, no new transport mechanism to introduce.
- **Alternatives considered**: Polling a status field (rejected — strictly less "real-time" than what the user asked for, and would need a new GET-polling loop on the frontend for no benefit over SSE, which already fits). WebSockets (rejected — heavier, bidirectional channel not needed for one-way progress reporting, and no precedent exists in this codebase).

## 2. How should multiple files be uploaded together?

- **Decision**: A new endpoint, `POST /Api/V1/DocumentIngestion/UploadDocumentsBatchStream`, accepts `files: list[UploadFile]` via one multipart request and processes them **one at a time, in the order received** (not concurrently), streaming progress events for whichever file is currently being processed.
- **Rationale**: The user confirmed (Question 2) they want multi-select with a new endpoint and per-file real-time progress. Processing sequentially (rather than with `asyncio.gather` across files) keeps the implementation simple and keeps Ollama's embedding load predictable and keeps the per-file progress stream easy to reason about (only ever one "active" file at a time). This is a deliberate v1 simplification, not a limitation discovered by accident.
- **Alternatives considered**: Concurrent processing of all files at once (rejected for v1 — more complex progress multiplexing in the stream, and no request from the user for files to finish in parallel; the UX requirement is "update each row as it happens," which sequential-with-progress already satisfies — rows for not-yet-started files simply show a "Queued" state).
- **Related, explicitly out of scope**: A full repo audit (run in this same working session) found that per-chunk embedding calls inside a single file are already sequential with no concurrency (`DocumentIngestionService._GenerateEmbeddingsAsynchronous` awaits one Ollama call at a time). That is a pre-existing performance characteristic of the ingestion pipeline, not something this feature introduces or needs to fix — noted here only so a future performance pass knows it was seen and deliberately not bundled into this feature.

## 3. Should the existing single-file `UploadDocument` endpoint be touched?

- **Decision**: No. It is left completely untouched. The new batch endpoint is a sibling, not a replacement, and shares logic with it only through small private helper methods extracted on `DocumentIngestionService` (file validation, parsing, chunking, per-chunk embedding, persistence) — never by modifying the existing method's body or signature.
- **Rationale**: Matches this project's own `CODING-RULES.md` §24 ("Existing Code Is the Source of Truth") and §26 ("Minimal-Change Rule"). The existing endpoint already works and is covered by the chat/KB query flow's assumptions; there is no reason to risk it.

## 4. How should the frontend consume an SSE stream from a `POST` request?

- **Decision**: A small new utility reads the `fetch()` response body via its `ReadableStream`, decodes it incrementally, and splits on blank lines to find `event:`/`data:` frames — the standard manual SSE-over-POST parsing approach (the browser's native `EventSource` API only supports `GET`, so it cannot be used here or for the existing, currently-unused `AskQuestionStream` endpoint either).
- **Rationale**: No SSE-consuming code exists anywhere in the frontend today (confirmed by grep — `AskQuestionStream` has zero callers), so this is new, but it is a small, generic, well-understood parsing loop (~30 lines) with no new dependency needed.
- **Alternatives considered**: An SSE client library (rejected — adds a dependency for something the fetch API already supports directly, and the existing `motion`/`@tanstack` dependency set has no precedent for one).

## 5. Where does the Knowledge Base view live in the app's structure?

- **Decision**: A new view rendered conditionally inside the existing single screen (`KnowledgeAssistantScreenController.tsx`), toggled by the sidebar's "Knowledge Base" button, replacing the chat pane's content area only — the sidebar itself, title bar, and theme toggle stay exactly as they are. No new TanStack Router route is added.
- **Rationale**: Confirmed as an assumption in the spec and consistent with the app having exactly one route today (`KnowledgeAssistantScreenRoute`) and the user's own phrasing ("instead of the chat screen on the right").

## 6. What does the upload modal look like, and where is its pattern taken from?

- **Decision**: Port a trimmed-down version of the sibling PLM project's `ModalSharedComponent.tsx` (portal-based, `motion/react` slide-up animation, backdrop blur, header/body/footer slots) into this project's `Shared/Components/`, keeping only the props this feature actually needs (no `sizeMode`/`heightMode` variants, no `headerActionsMobileRow`, etc. — those exist in PLM for screens this app doesn't have). A new `DocumentUploadModalController.tsx` under `Features/KnowledgeAssistant/Components/` builds the per-file progress rows on top of it, matching this project's existing `ModalController` naming/location convention (`CODING-RULES.md` §7).
- **Rationale**: This is exactly what the user asked for ("find out how the modals are created" in the other We.PLM projects) and this project already depends on `motion/react`, so no new dependency is introduced.
