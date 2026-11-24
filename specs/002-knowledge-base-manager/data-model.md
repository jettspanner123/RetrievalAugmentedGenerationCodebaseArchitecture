# Data Model: Knowledge Base Manager Screen

No database schema changes. This feature reads and writes the existing `RK_DocumentsTBL` / `RK_ChunksTBL` tables exactly as the already-working single-file ingestion pipeline does. Everything new below is an in-flight (streamed, never persisted) shape.

## Existing entity reused as-is

### Indexed Document (`DocumentEntity` / `IngestedDocumentDTO`)

Already defined in `Database/Entities/DocumentEntity.py`. Fields relevant to this feature:

| Field | Type | Notes |
|---|---|---|
| `Id` | UUID | Primary key |
| `FileName` | string | Original file name |
| `FileExtension` | string | e.g. `.pdf` |
| `FileSize` | integer (bytes) | |
| `MimeType` | string | |
| `ContentHash` | string (SHA-256) | Unique — drives duplicate detection |
| `Status` | string | Always `"Completed"` when a row exists (failed ingestions are never persisted — see Assumptions in spec.md) |
| `ChunkCount` | integer | |
| `CreatedAt` | datetime | Used for list ordering (newest first) |

No new fields, no new migration.

## New shapes (streamed only — never written to the database)

These exist only for the lifetime of one SSE response and are defined as new Pydantic DTOs (backend) and matching TypeScript interfaces (frontend), not as database entities.

### `UploadProgressEventDTO` (backend) / `DocumentUploadProgressEventInterfaceModel` (frontend)

One event per stage change, for whichever file is currently being processed.

| Field | Type | Notes |
|---|---|---|
| `FileIndex` | integer | Position of this file in the batch the user selected (0-based) |
| `FileName` | string | Echoed back so the UI can match the event to the right row without relying on ordering alone |
| `Stage` | enum string | `"Queued"` \| `"Uploading"` \| `"Parsing"` \| `"Chunking"` \| `"Embedding"` \| `"Saving"` |
| `CurrentChunk` | integer \| null | Only populated during `"Embedding"` |
| `TotalChunks` | integer \| null | Only populated during `"Embedding"` |

### `UploadFileResultDTO` (backend) / `DocumentUploadFileResultInterfaceModel` (frontend)

One event per file, once that file finishes (success, duplicate, or failure) — this is what lets the UI stop showing a spinner for that row and move the result into the visible document list.

| Field | Type | Notes |
|---|---|---|
| `FileIndex` | integer | |
| `FileName` | string | |
| `Status` | enum string | `"Completed"` \| `"Duplicate"` \| `"Failed"` |
| `Document` | `IngestedDocumentDTO` \| null | Present when `Status` is `Completed` or `Duplicate` (the existing or newly-created row) |
| `ChunksCreated` | integer | `0` for `Duplicate`/`Failed` |
| `ErrorMessage` | string \| null | Present only when `Status` is `Failed` |

### `BatchUploadSummaryDTO` (backend) / `DocumentUploadBatchSummaryInterfaceModel` (frontend)

One event at the very end of the stream, after every file has a result.

| Field | Type | Notes |
|---|---|---|
| `TotalFiles` | integer | |
| `SucceededCount` | integer | |
| `DuplicateCount` | integer | |
| `FailedCount` | integer | |

## State transitions (per file, within one batch)

```
Queued → Uploading → Parsing → Chunking → Embedding → Saving → (Completed | Duplicate | Failed)
```

- `Duplicate` short-circuits straight from `Uploading` (content hash is checked immediately after the file is read, before parsing/chunking/embedding work is spent on it) — matches the existing single-file endpoint's own duplicate-detection order.
- `Failed` can occur at any stage; whatever work was done for that file is discarded (temp file removed, no partial `DocumentEntity`/`ChunkEntity` rows committed) — matches the existing single-file endpoint's cleanup-on-failure behavior.
- Every other file in the batch continues regardless of one file's outcome.
