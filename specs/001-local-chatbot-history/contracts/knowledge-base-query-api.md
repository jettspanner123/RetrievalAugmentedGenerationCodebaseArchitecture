# Contract: KnowledgeBaseQuery API (existing, consumed by this feature)

All endpoints already exist in `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC`'s
`KnowledgeBaseQueryController`. This feature does not add or change any of them — it makes the
Client actually call them instead of a mock. Documented here as the contract the Client's
`KnowledgeBaseQueryService.ts` must implement against.

All responses are wrapped in the project-wide `APIResponse<T>` envelope (`Status`, `Message`,
`Data`, `Errors`) per `CODING-RULES.md` §12 — every shape below is the `Data` payload.

## POST `/Api/V1/KnowledgeBaseQuery/AskQuestion`

Ask a question, optionally continuing an existing conversation.

**Request body**:
```json
{
  "Question": "string, 1-4000 chars, required",
  "ConversationId": "UUID, optional — omit to start a new conversation",
  "TopK": "int, 1-20, optional, default 10"
}
```

**Response `Data`** (`QueryResponseDTO`):
```json
{
  "ConversationId": "UUID",
  "Question": "string",
  "Answer": "string",
  "Citations": [
    {
      "DocumentId": "UUID",
      "DocumentName": "string",
      "StoragePath": "string | null",
      "ChunkIndex": "int",
      "ContentSnippet": "string",
      "RelevanceScore": "float"
    }
  ],
  "CreatedAt": "ISO 8601 timestamp"
}
```

**Errors**: `400` (empty/invalid question, via `ValidationException`), `404` (if `ConversationId`
is provided but doesn't exist), `500` (unexpected — includes the local model being unreachable).

**Behavioral notes this feature depends on**: the server resolves/creates the conversation,
loads its full prior message history, and includes that history when generating `Answer` — the
Client does not need to (and must not) re-send prior messages itself; it only sends the new
`Question` and the `ConversationId` to continue.

## POST `/Api/V1/KnowledgeBaseQuery/AskQuestionStream`

Same semantics as `AskQuestion`, served as Server-Sent Events (token-by-token). **Not used by
this feature's first pass** — documented for completeness since it already exists; see
`research.md`'s "Frontend integration approach" for why the one-shot endpoint is used first.

## GET `/Api/V1/KnowledgeBaseQuery/GetConversations`

No parameters. Returns every persisted conversation (no pagination, no per-user scoping — matches
the project's single-user, no-auth context).

**Response `Data`** (`list[ConversationDTO]`):
```json
[
  { "Id": "UUID", "Title": "string", "CreatedAt": "ISO 8601", "UpdatedAt": "ISO 8601" }
]
```

## GET `/Api/V1/KnowledgeBaseQuery/GetConversationMessages?conversationId={UUID}`

**Query parameter**: `conversationId` (UUID, required).

**Response `Data`** (`list[MessageDTO]`, ordered oldest-first):
```json
[
  {
    "Id": "UUID",
    "ConversationId": "UUID",
    "Role": "user | assistant",
    "Content": "string",
    "Citations": [ "... same CitationDTO shape as above ..." ],
    "CreatedAt": "ISO 8601"
  }
]
```

**Errors**: `400` if `conversationId` is missing/invalid (via `KnowledgeBaseQueryAssertion`).

## What the Client must change to satisfy this contract

`Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService.ts` currently returns mock data
from all three methods it exposes (`askQuestion`, `getConversations`, `getConversationMessages`).
Each must instead issue the corresponding HTTP call above, unwrap `APIResponse.Data`, and surface
`APIResponse.Message`/`Errors` as a thrown error on failure (so the existing
`TanstackQueryClientService.ts` mutation/query error handling, already wired into the UI, keeps
working unchanged).
