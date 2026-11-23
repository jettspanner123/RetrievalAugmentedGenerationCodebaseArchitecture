# Phase 1 Data Model: Working Local Chatbot with Conversation History

No new entities, no migration. This documents the existing persistence model this feature relies
on (`RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/Database/Entities/`), for reference
during implementation and verification.

## Conversation

Maps to `RK_ConversationsTBL`.

| Field | Type | Notes |
|---|---|---|
| `Id` | UUID (PK) | Generated on creation |
| `Title` | string, not null | Set once, from the first 80 characters of the first user message |
| `CreatedAt` | timestamp (tz-aware) | Set on creation |
| `UpdatedAt` | timestamp (tz-aware) | Auto-updates on any change |

**Relationships**: one Conversation has many Messages (`Messages`, cascade delete-orphan, ordered
by `CreatedAt` ascending).

**Validation rules** (already enforced by the existing `KnowledgeBaseQueryAssertion` /
`QueryRequestDTO`): a `ConversationId` passed in a request must reference an existing conversation
or be omitted entirely (omission creates a new one) — there is no "create with an explicit ID"
path.

**State transitions**: a conversation has no explicit status field. Its only meaningful state is
"exists, with N messages" — there is no archived/deleted/closed state in this round.

## Message

Maps to `RK_MessagesTBL`.

| Field | Type | Notes |
|---|---|---|
| `Id` | UUID (PK) | Generated on creation |
| `ConversationId` | UUID (FK → Conversation.Id, `ON DELETE CASCADE`) | Indexed |
| `Role` | string | `"user"` or `"assistant"` (not a DB-level enum — convention enforced in code) |
| `Content` | text | The message body |
| `CitationsJson` | text, nullable | JSON-serialized list of citations backing an assistant reply; `null`/absent for user messages or answers with no citations |
| `CreatedAt` | timestamp (tz-aware) | Set on creation; used for ordering |

**Relationships**: many Messages belong to one Conversation (`Conversation`, back-populates
`Messages`).

**Validation rules**: `Content` must not be empty/whitespace-only (spec FR-007) — enforced before
a `MessageEntity` is created, not at the database layer.

**Ordering**: Messages are always loaded `ORDER BY CreatedAt ASC` for both (a) assembling
multi-turn context sent to the model, and (b) rendering a resumed conversation's history —
the same ordering serves both purposes, so there is no risk of the two views disagreeing.

## Relationship to in-flight request/response shapes (not persisted, for contract reference)

These Pydantic DTOs already exist and are not changed by this feature; listed here because
`data-model.md` is the natural place to see how the persisted shape above maps onto them.

- `QueryRequestDTO`: `Question` (string, 1-4000 chars), `ConversationId` (UUID, optional),
  `TopK` (int, 1-20, default 10 — retrieval parameter, unrelated to history).
- `QueryResponseDTO`: `ConversationId`, `Question`, `Answer`, `Citations: list[CitationDTO]`,
  `CreatedAt`.
- `ConversationDTO`: `Id`, `Title`, `CreatedAt`, `UpdatedAt` — one row per Conversation entity,
  used for the sidebar list.
- `MessageDTO`: `Id`, `ConversationId`, `Role`, `Content`, `Citations: list[CitationDTO]`,
  `CreatedAt` — one row per Message entity, used when resuming a conversation.
- `CitationDTO`: `DocumentId`, `DocumentName`, `StoragePath`, `ChunkIndex`, `ContentSnippet`,
  `RelevanceScore`.
