# Feature Specification: Knowledge Base Manager Screen

**Feature Branch**: `002-knowledge-base-manager`

**Created**: 2026-11-24

**Status**: Draft

**Input**: User description: "What i want to do is that, create a new feature, when we click on the "Knowledge Base" button, then instead of the the chat screen on the right, there should be a place or screen, where all the already vectorised files or knowledge base file should already be showing here please, and here we should have a feature where user can seleect a file and can send the file to the backend where it will add it to the knowledge bease also please, while uploading and while the file is adding to knowledge bease, everything should have a loading modal please, with real time updates and what not please, you Can you rest of the projects Using the get Nexus and find out how the modals are created, also in this screen i can search fils that i have indexed, Now give me a comprehensive questionnaire so that you and I are on the same page"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Browse the indexed knowledge base (Priority: P1)

A user clicks the "Knowledge Base" button in the sidebar (currently a disabled placeholder) and the right-hand pane, which normally shows the chat conversation, switches to a list of every file already ingested into the knowledge base — its name, type, size, status, and when it was added.

**Why this priority**: Without a working list, there is nothing to click into, search, or add to — this is the foundation every other story depends on, and it is also the simplest slice to ship and demo on its own.

**Independent Test**: Click "Knowledge Base" with at least one previously-ingested document in the database; confirm it appears in the list with correct metadata, and that clicking back to "chat" returns to the conversation exactly as it was left.

**Acceptance Scenarios**:

1. **Given** the knowledge base contains 3 ingested documents, **When** the user clicks "Knowledge Base", **Then** the right pane shows all 3 documents with file name, type, and size, instead of the chat conversation.
2. **Given** the knowledge base is empty, **When** the user opens the Knowledge Base view, **Then** an empty-state message is shown instead of a blank list.
3. **Given** the user is on the Knowledge Base view, **When** they click back to the chat, **Then** their in-progress conversation (draft text, message history) is unchanged.

---

### User Story 2 - Add new files to the knowledge base (Priority: P1)

From the Knowledge Base view, the user selects one or more files from their computer and uploads them together in a single batch. While the backend is validating, parsing, chunking, embedding, and saving each file, a loading modal is shown with one row per file, each updating live through its own stages (e.g. Uploading → Parsing → Chunking → Embedding → Saved), and finished files appear in the list as soon as they're done — no need to wait for the whole batch.

**Why this priority**: This is the other half of the MVP — browsing existing files is only half the feature; the user explicitly asked for the ability to add new files from this screen, including selecting several at once.

**Independent Test**: Select 2-3 supported files at once (e.g. a `.pdf` and a `.docx`), upload them, watch each row's stage progress live and independently, and confirm every file appears in the list afterward with a non-zero chunk count.

**Acceptance Scenarios**:

1. **Given** the user is on the Knowledge Base view, **When** they choose one or more supported files to upload, **Then** a loading modal opens immediately showing one row per selected file, and the batch is sent to the backend as a single request.
2. **Given** a batch upload is in progress, **When** one file's stage changes (e.g. moves from "Parsing" to "Embedding"), **Then** only that file's row updates — the other rows keep showing their own current stage independently.
3. **Given** a batch upload is in progress, **When** an individual file finishes successfully, **Then** that file's row shows a success state and the file appears at the top of the list immediately, without waiting for the rest of the batch or a manual refresh.
4. **Given** one file in a batch fails (unsupported type, unreadable content, oversized file, or a backend error) while others succeed, **When** the failure occurs, **Then** only that file's row shows a clear error message — the other files in the same batch continue and are unaffected.
5. **Given** the user uploads a file whose exact content already exists in the knowledge base, **When** the backend detects the duplicate, **Then** that file's row communicates that it was already indexed rather than creating a second copy or showing it as an error.

---

### User Story 3 - Search indexed files (Priority: P2)

From the Knowledge Base view, the user types into a search box to narrow the file list down to files matching what they typed.

**Why this priority**: Useful once the list grows beyond a handful of files, but the view is still functional without it (P1 stories deliver value on their own).

**Independent Test**: With several files indexed, type a partial file name into the search box and confirm only matching files remain visible, with the full list restored when the box is cleared.

**Acceptance Scenarios**:

1. **Given** multiple indexed files, **When** the user types part of a file name, **Then** only files whose name contains that text remain visible.
2. **Given** a search query with no matches, **When** the user finishes typing, **Then** a "no files match" message is shown instead of an empty list.

---

### Edge Cases

- What happens when the user tries to upload a file type the backend doesn't support (e.g. a `.zip`)? → Rejected with a specific, readable error naming the supported types, before or immediately after the modal opens; if mixed into a multi-file batch, only that file's row is rejected — the rest of the batch proceeds.
- What happens when the user closes/navigates away from the Knowledge Base view while a batch upload is still in progress? → The modal blocks switching back to the chat view until the batch finishes (matches FR-005); this is a single-screen app, so there is no separate page to navigate away to.
- What happens if the backend/Ollama embedding service is unreachable mid-upload? → Surfaced as a failed row for every in-flight file in that batch, matching the existing backend error-cleanup behavior (no orphaned file left on disk, no partial document row saved).
- What happens when the user selects a second batch while a previous batch is still uploading? → The upload control is disabled while a batch is in progress — only one batch (of one or more files) uploads at a time.
- What happens to a file that fails ingestion — does it leave any trace in the list for the user to see or retry, or does it simply never appear? → It never appears in the list. The error is shown once, in that file's row in the modal, for that session only; nothing is persisted about the failure (matches the backend's existing behavior of deleting the temp file and saving nothing on failure). The user can select the same file again to retry.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST replace the "Knowledge Base" sidebar button's current disabled placeholder with a working control that switches the right-hand pane between the existing chat view and a new Knowledge Base view, without navigating away from the app's single screen or losing in-progress chat state.
- **FR-002**: The Knowledge Base view MUST display every document already indexed in the knowledge base, retrieved from the existing `GetDocuments` endpoint, showing at minimum: file name, file type/extension, file size, status, chunk count, and the date it was added.
- **FR-003**: The Knowledge Base view MUST provide a control to select one or more files from the user's computer at once and submit them together as a single batch upload.
- **FR-004**: The system MUST restrict selectable/uploadable files to the extensions the backend already accepts (`.txt .md .markdown .pdf .docx .doc .xlsx .xls .pptx .ppt .csv .json .xml .html .png .jpg .jpeg .webp .bmp .tiff`), rejecting anything else before it reaches the backend where practical.
- **FR-005**: The system MUST provide a new backend endpoint, separate from the existing single-file `UploadDocument` endpoint, that accepts multiple files in one request and processes each one (validate → parse → chunk → embed → save) independently, so one file's failure does not stop the others in the same batch.
- **FR-006**: The new batch endpoint MUST stream real-time progress events back to the client as each file moves through its stages (e.g. Uploading → Parsing → Chunking → Embedding → Saved/Failed/Duplicate), identifying which file each event belongs to, reusing this backend's existing Server-Sent-Events pattern (the same mechanism already used for streaming chat answers).
- **FR-007**: While a batch upload is in progress, the system MUST show a loading modal with one row per file, each row updating live and independently from the stream in FR-006, and the modal MUST NOT be dismissible by accident mid-upload.
- **FR-008**: As each individual file in a batch finishes successfully, the system MUST add it to the visible file list immediately, without waiting for the rest of the batch or requiring a manual refresh.
- **FR-009**: On a duplicate file in a batch (same content hash as an existing document), that file's row MUST inform the user it was already indexed rather than presenting it as a new error or a second entry; the rest of the batch continues unaffected.
- **FR-010**: On a failed file in a batch (validation error or unexpected backend error), that file's row MUST show a readable error message, nothing about the failed file is persisted, and the rest of the batch continues unaffected; the app MUST remain in a usable state (no stuck modal, no crash).
- **FR-011**: The Knowledge Base view MUST provide a search input that filters the visible file list by file name as the user types, entirely against the already-loaded list (no new backend search endpoint).
- **FR-012**: The loading modal's visual style (backdrop, animation, layout) MUST follow this app's existing UI conventions (Tailwind + `motion/react`, light/dark theme support) consistent with the modal patterns found in sibling We.PLM projects.

### Key Entities

- **Indexed Document** (existing `RK_DocumentsTBL` / `IngestedDocumentDTO`): a file already processed into the knowledge base — file name, extension, size, MIME type, content hash (used for duplicate detection), status, chunk count, and creation date. No schema changes needed for Browse/Search.
- **Batch Upload Progress Event** (new, in-flight only — not persisted): one event per file per stage change, carrying which file (e.g. by its position/name in the batch), the current stage, and — on completion — either the resulting Indexed Document, a "duplicate" marker, or an error message. Exists only for the lifetime of the streamed response; nothing about it is written to the database on failure.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user can go from clicking "Knowledge Base" to seeing the full list of indexed files in under 1 second on a local knowledge base of up to a few hundred documents.
- **SC-002**: A user can upload a batch of supported files and see each one appear in the list as soon as it finishes, with no manual refresh, in 100% of successful-ingestion attempts.
- **SC-003**: A user can find a specific indexed file by typing part of its name in under 5 seconds, without leaving the Knowledge Base view.
- **SC-004**: 100% of failed files leave the user able to immediately retry or dismiss, with zero app restarts needed to recover, and without interrupting other files in the same batch.
- **SC-005**: While a batch is uploading, the user can tell at a glance which stage each individual file is at, without guessing whether the app is still working.

## Assumptions

- The "Knowledge Base" button replaces the chat pane with a new view within the app's single existing screen/route (a mode switch), rather than introducing a new router route — this matches the user's own phrasing ("instead of the chat screen on the right") and the app's current single-route architecture.
- Browsing uses the existing `GET /Api/V1/DocumentIngestion/GetDocuments` endpoint as-is (FR-002). Uploading uses a **new** batch endpoint (FR-005/FR-006), separate from and in addition to the existing single-file `UploadDocument` endpoint — the existing endpoint is left untouched for any other caller.
- Search is by file name only, performed client-side against the already-fetched list — not full-text search across document content (no backend search endpoint exists today, and none is added for this feature).
- File selection uses a standard browser file picker (`<input type="file multiple>`) rather than Tauri's native OS file dialog, since no Tauri dialog plugin is currently installed in this project — avoiding a new dependency.
- Deleting/removing a document from the knowledge base is out of scope for this feature (no delete endpoint exists today); this view is add-and-browse only.
- Re-indexing or re-processing an already-indexed file is out of scope; the existing duplicate-detection behavior (by content hash) is reused as-is.
- Failed uploads are never persisted to the database (matches current single-file endpoint behavior) — a failed file leaves no row, no "Failed" status, and no retry history; the user simply tries again by reselecting the file.
