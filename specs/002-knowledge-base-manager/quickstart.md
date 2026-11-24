# Quickstart: Knowledge Base Manager Screen

## Prerequisites

- Ollama running locally with `bge-m3` (embedding) and `qwen2.5:3b` (generation) pulled.
- PostgreSQL running with the existing `RetreviaKentroApplicationDatabase` and all current Alembic migrations applied (no new migration is needed for this feature).
- A few files of different supported types on hand to upload (e.g. one `.pdf`, one `.docx`, one `.txt`), plus one unsupported file (e.g. `.zip`) to exercise the rejection path, and one file you've already ingested before, to exercise the duplicate path.

## Run it

From the repo root:

```bash
bun run start
```

This launches the FastAPI Orchestrator (`http://localhost:8000`) and the Tauri Client together (see `turbo.json` / root `package.json`).

## Validation scenarios

### 1. Browse (User Story 1)

1. With at least one document already ingested (from a prior session, or via the existing `/Api/V1/DocumentIngestion/UploadDocument` endpoint), open the app and click the sidebar's **Knowledge Base** button.
2. **Expect**: the chat pane is replaced by a list of indexed documents (name, type, size, status, chunk count, date added). Clicking back to the chat view restores any in-progress conversation untouched.
3. With zero documents ingested (fresh database), repeat step 1.
4. **Expect**: an empty-state message instead of a blank area.

### 2. Batch upload with live per-file progress (User Story 2)

1. From the Knowledge Base view, open the upload control and select 2-3 supported files at once (mix file types, e.g. a `.pdf` and a `.docx`).
2. **Expect**: a modal opens immediately showing one row per selected file. Rows update live and independently as each file moves through its stages — watch for the `Embedding` stage showing a chunk counter (e.g. "Embedding 7 / 42") on at least one file with enough content to produce multiple chunks.
3. **Expect**: as each file finishes, its row shows success and that file appears at the top of the Browse list immediately — without waiting for the other files in the batch.
4. Re-select one of the files you just successfully uploaded (same exact file) together with a brand-new file.
5. **Expect**: the already-ingested file's row shows "already indexed" (duplicate), the new file still proceeds normally, and the duplicate is not added a second time to the list.
6. Select an unsupported file type (e.g. `.zip`) together with a supported one.
7. **Expect**: the unsupported file's row shows a clear rejection error; the supported file in the same batch still completes normally; the modal does not get stuck and can be dismissed once all rows are terminal.
8. Stop the Ollama service, then attempt an upload.
9. **Expect**: the in-flight file's row shows a failure with a readable error message (not a silent hang, not an app crash); nothing about the failed file appears in the Browse list afterward.

### 3. Search (User Story 3)

1. With several files indexed, type part of a file name into the Knowledge Base view's search box.
2. **Expect**: the visible list narrows to only matching file names, instantly (no network request — confirm via the browser/devtools network panel that no new request fires on keystroke).
3. Type something that matches nothing.
4. **Expect**: a "no files match" message instead of an empty list.
5. Clear the search box.
6. **Expect**: the full list reappears.

## What this does not cover (explicitly out of scope — see spec.md Assumptions)

- Deleting an indexed document.
- Searching by document content (only file name is matched).
- Re-processing/re-indexing an already-ingested file.
