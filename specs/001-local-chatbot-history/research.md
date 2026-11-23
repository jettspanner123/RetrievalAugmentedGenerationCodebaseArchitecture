# Phase 0 Research: Working Local Chatbot with Conversation History

No items in the Technical Context were marked `NEEDS CLARIFICATION` — this feature operates
entirely within an existing, already-decided architecture (see `ARCHITECTURE.md`,
`RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md`, and the entities already
in `Database/Entities/`). The "research" below documents the already-made decisions this plan
builds on and why they hold, rather than evaluating open alternatives.

## Generation model: `qwen2.5:3b`

- **Decision**: Use `qwen2.5:3b` (already installed locally, 1.9GB) as `GENERATION_MODEL` for this
  feature, replacing the currently-configured `qwen2.5vl:7b`.
- **Rationale**: User-specified. It is also a better fit for this round's scope than the vision
  model currently in `.env` — `qwen2.5vl:7b` is a vision-language model, not intended as the
  primary text-chat generator (see `ARCHITECTURE.md`'s model-tiering table, which already
  documents `qwen3:30b` as the originally-intended local/testing text model — `.env` had simply
  never been updated to match either). `qwen2.5:3b` is smaller and CPU-inference-friendly,
  consistent with this machine having no GPU acceleration for Ollama.
- **Alternatives considered**: Leaving `qwen2.5vl:7b` configured (rejected — wrong model class for
  plain chat, and not what the user asked for); `qwen3:30b` per `ARCHITECTURE.md`'s original
  tiering table (rejected for *this* round — user explicitly asked for `qwen2.5:3b` for the
  "basics first" pass; `ARCHITECTURE.md`'s model-tiering table should be updated to reflect this
  as the actual current local/testing model, since it's now what's really configured).

## Conversation & message persistence

- **Decision**: Reuse the existing `RK_ConversationsTBL` / `RK_MessagesTBL` schema and the
  existing conversation-resolution logic in `KnowledgeBaseQueryService.AskQuestionAsynchronous`
  unchanged. No new tables, no new ORM entities, no migration.
- **Rationale**: This already satisfies spec FR-002/FR-003/FR-004: a `ConversationEntity` is
  created on the first message of a new conversation (title = first 80 characters of that
  message), subsequent messages reuse it via `ConversationId`, and every call loads the full
  prior `MessageEntity` history ordered by `CreatedAt` before building the prompt. Building a
  second schema or a parallel history mechanism would duplicate working code for no benefit.
- **Alternatives considered**: A separate "chat session" concept distinct from the existing
  `ConversationEntity` (rejected — no requirement distinguishes them, and it would fragment
  history across two mechanisms); client-side-only history (e.g., keeping the message list only
  in the Tauri app's memory/local storage) (rejected — spec FR-003/US3 explicitly requires
  surviving an application restart, which rules out memory-only storage).

## Full history vs. windowed/truncated context

- **Decision**: Keep sending the full prior-message list for a conversation, as the existing code
  already does — no truncation, summarization, or token-budget capping in this round.
- **Rationale**: Matches spec Assumptions (explicitly out of scope for this round) and
  `qwen2.5:3b`'s context window is large enough (32K tokens) that short "basic conversations" in
  this testing phase won't realistically hit the limit.
- **Alternatives considered**: Capping to the last N messages or a token budget (rejected for now
  — premature for the stated scope; flagged as a known future limitation, not a blocking risk,
  since a conversation would have to grow very large before this matters).

## Frontend integration approach

- **Decision**: Replace the mock implementation in the Client's
  `Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService.ts` with real HTTP calls to the
  Orchestrator's existing `/Api/V1/KnowledgeBaseQuery/*` endpoints, keeping the same method
  signatures the `TanstackQueryClientService.ts` hub already calls (`askQuestion`,
  `getConversations`, `getConversationMessages`) so no UI component needs to change.
- **Rationale**: The chat screen, its mutations/queries, and its rendering (including the
  citations footer) are already built against these exact method shapes — only the
  method *bodies* are mocked. This is the smallest change that makes the existing UI real.
- **Alternatives considered**: Wiring directly to the SSE streaming endpoint
  (`AskQuestionStream`) instead of the one-shot `AskQuestion` (deferred, not rejected — the
  streaming endpoint already exists server-side and was the explicit plan for a future round per
  earlier project discussion; for *this* "basics first" pass, the one-shot endpoint is simpler to
  verify end-to-end first, and swapping to streaming later is a contained change in the same
  service file).

## What this plan explicitly does not change

- No change to `RK_ConversationsTBL` / `RK_MessagesTBL` schema or any Alembic migration.
- No change to retrieval/citation logic (`_RetrieveChunksHybridAsynchronous` and friends) — if the
  knowledge base is empty, the existing "answer from general knowledge" fallback already documented
  in the system prompt applies unchanged.
- No authentication, no multi-tenancy — unchanged project-wide decisions.
