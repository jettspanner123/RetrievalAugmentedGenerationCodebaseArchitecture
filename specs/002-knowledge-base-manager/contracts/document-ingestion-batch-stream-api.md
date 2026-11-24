# Contract: Batch Document Upload (Streaming)

New endpoint added to the existing `DocumentIngestionController` (`Features/DocumentIngestion/`). Does not change the existing `UploadDocument` or `GetDocuments` endpoints — see `specs/001-local-chatbot-history/contracts/` for those.

## `POST /Api/V1/DocumentIngestion/UploadDocumentsBatchStream`

**Request**: `multipart/form-data`

| Field | Type | Notes |
|---|---|---|
| `files` | one or more file parts | Each validated against the same rules as the existing single-file endpoint: allowed extensions (`.txt .md .markdown .pdf .docx .doc .xlsx .xls .pptx .ppt .csv .json .xml .html .png .jpg .jpeg .webp .bmp .tiff`) and 50MB max size per file. |

**Response**: `200 OK`, `Content-Type: text/event-stream` (matches `AskQuestionStream`'s existing headers: `Cache-Control: no-cache`, `Connection: keep-alive`, `X-Accel-Buffering: no`).

A validation failure that applies to the whole request (e.g. zero files selected) is returned as the project's normal `APIResponse` JSON envelope at `400`, **before** the stream begins — consistent with every other endpoint in this codebase (see data-model.md's note on the audit finding about the existing `AskQuestionStream` endpoint skipping this; this new endpoint must not repeat that gap).

### Event stream body

Each event is one SSE frame: `event: <name>\ndata: <JSON>\n\n`.

1. **`progress`** — zero or more, one per stage change for the file currently being processed:
   ```
   event: progress
   data: {"FileIndex": 0, "FileName": "Policy.pdf", "Stage": "Embedding", "CurrentChunk": 7, "TotalChunks": 42}
   ```
2. **`fileComplete`** — exactly one per file, once that file reaches a terminal state:
   ```
   event: fileComplete
   data: {"FileIndex": 0, "FileName": "Policy.pdf", "Status": "Completed", "Document": { ...IngestedDocumentDTO fields... }, "ChunksCreated": 42, "ErrorMessage": null}
   ```
   or, on failure:
   ```
   event: fileComplete
   data: {"FileIndex": 1, "FileName": "Corrupt.pdf", "Status": "Failed", "Document": null, "ChunksCreated": 0, "ErrorMessage": "No readable text could be extracted from the document."}
   ```
3. **`batchComplete`** — exactly one, after the last file's `fileComplete`:
   ```
   event: batchComplete
   data: {"TotalFiles": 2, "SucceededCount": 1, "DuplicateCount": 0, "FailedCount": 1}
   ```
4. Stream terminator (matches the existing chat stream's own convention):
   ```
   data: [DONE]

   ```

### Client contract

- The client MUST key UI rows by `FileIndex` (not array position after re-renders), since `FileName` alone is not guaranteed unique within a batch.
- The client MUST treat a dropped/aborted connection (no `batchComplete` ever received) as "unknown outcome for any file still without a `fileComplete`" and prompt the user to re-check the document list rather than assuming success or failure.
- One file's `Failed` status MUST NOT stop the client from continuing to render updates for the remaining files — the stream itself never stops early because of one failure.

## Reused, unchanged

- `GET /Api/V1/DocumentIngestion/GetDocuments` — used as-is by User Story 1 (Browse) and after each `fileComplete`/`batchComplete` event to refresh the visible list (or the client may append `Document` from each `fileComplete` event directly instead of refetching — implementation's choice, not a contract requirement).
