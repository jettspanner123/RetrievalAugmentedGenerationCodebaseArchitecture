# Architecture

**RetreviaKentro.** See [`CONTEXT.md`](./CONTEXT.md) for the why. This document covers the how: services, data flow, storage, and the model tiering strategy.

## Services

```text
RetrievalAugmentedGenerationCodebaseArchitecture/
├── RetrievalAugmentedGenerationClientServiceLayerMSC/        # Tauri + React + TypeScript
└── RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/  # FastAPI backend
```

Two services, no more — there is deliberately **no separate AI/retrieval microservice**. All ingestion, retrieval, and generation logic lives inside the single FastAPI Orchestrator. A dedicated AI service layer (mirroring the pattern used in some sibling projects) can be split out later if/when the Orchestrator's RAG responsibilities outgrow a single service — not before.

### Client — `RetrievalAugmentedGenerationClientServiceLayerMSC`

Tauri + React 19 + TypeScript + Vite, governed by its own `CODING-RULES.md` (MSC pattern, ported from PLM Infrastructure Register's client architecture). Today it's a single permanent screen: **RetreviaKentro**, a full-screen knowledge-assistant chat UI (1:1 port of PLM's `ChatAssistantSharedComponent`, reskinned — see `Features/KnowledgeAssistant/KnowledgeAssistantScreenController.tsx`'s own provenance note). It is **not yet wired to the Orchestrator** — `Services/KnowledgeBaseQueryService.ts` returns mock data, clearly marked, pending a future round. The document-upload/knowledge-base-management screen described below is not built yet (its sidebar entry point is a placeholder button).

### Orchestrator — `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC`

The FastAPI backend. Owns everything: the API surface, document ingestion pipeline, chunking, embedding, hybrid retrieval, reranking, and LLM-backed answer generation.

**Stack:**

| Concern | Choice |
|---|---|
| API framework | FastAPI |
| Validation & serialization | Pydantic v2 |
| ORM | SQLAlchemy 2.0 (async) |
| Database | PostgreSQL |
| Vector search | pgvector |
| Migrations | Alembic |
| PostgreSQL driver | psycopg 3 (async) |
| Async runtime | Uvicorn |
| Dependency management | uv |
| Testing | pytest + HTTPX |
| Linting & formatting | Ruff |
| Configuration | pydantic-settings |
| Logging | structlog |
| API documentation | Scalar |
| Coding conventions | `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md` (binding) |

**Deferred (not built yet, revisit when there's an actual multi-service/async-job need):**

| Concern | Deferred choice |
|---|---|
| Messaging / event bus | Kafka |
| Caching & background jobs | Redis + ARQ |

## Data flow

```
                 ┌─────────────────────────────┐
  Manual upload  │   Tauri Client (future)      │   Chat / Q&A (future)
  ───────────────►   knowledge-base management  ◄──────────────────────┐
                 └──────────────┬──────────────┘                       │
                                │ HTTP (/Api/V1/...)                    │
                                ▼                                       │
                 ┌─────────────────────────────────────────────────────┴───┐
                 │          Orchestrator (FastAPI)                         │
                 │                                                          │
                 │  1. Ingestion:  parse → OCR (if scanned) → chunk         │
                 │                 → embed → store                         │
                 │  2. Retrieval:  hybrid search (vector + full-text)       │
                 │                 + metadata filters → rerank             │
                 │  3. Generation: build grounded prompt → call local LLM  │
                 │                 → return cited answer                   │
                 └───────────┬───────────────────────────┬────────────────┘
                             │                            │
                             ▼                            ▼
                 ┌───────────────────────┐    ┌──────────────────────────┐
                 │ PostgreSQL + pgvector │    │  Ollama (local inference) │
                 │ retrieval_augmented_  │    │  generation / embedding /  │
                 │ generation            │    │  reranking models          │
                 └───────────────────────┘    └──────────────────────────┘
```

### Ingestion pipeline

1. **Parse** — format-specific extraction (PDF, Markdown, Word/Office, email, SharePoint export, DB record export) into plain text + metadata.
2. **OCR** (scanned documents / images only) — a dedicated OCR library (e.g. PaddleOCR or docTR) extracts text deterministically. The vision-language model (`qwen2.5vl:7b` locally) is reserved for content OCR genuinely can't handle — diagrams, charts, photos with embedded meaning — not used as the default path for every image.
3. **Chunk** — split parsed text into retrieval-sized chunks (exact chunking strategy, size, and overlap are an Orchestrator-internal implementation detail, not a fixed architectural constraint — tune during build-out).
4. **Embed** — each chunk is embedded via the active embedding model (see Model Tiering below) and stored alongside its source metadata.

### Retrieval

**Hybrid**: vector similarity search (pgvector) combined with PostgreSQL full-text search, so exact-term queries (policy numbers, product codes, names) aren't lost to pure semantic similarity. Supports metadata filtering (document type, ingestion date, source, and whatever else proves useful once real content exists) at query time. Candidates are passed through a reranking model before being handed to the generation step.

### Generation

The reranked top-k chunks are assembled into a grounded prompt and sent to the local LLM via Ollama. No cloud LLM calls — ever, by design (see `CONTEXT.md` non-goals).

## Model tiering

Models are **environment-driven configuration**, not hardcoded — selected via `pydantic-settings`, following the Singleton `Settings` pattern mandated by `CODING-RULES.md`. Two profiles exist today:

| Role | Local / testing profile (this laptop) | Production profile (future server) |
|---|---|---|
| Generation (LLM) | `qwen2.5:3b` | `llama3.3:70b` |
| Embedding | `bge-m3` | *TBD — pick a larger/stronger embedder once the production server exists* |
| Reranking | `qllama/bge-reranker-v2-m3` | *TBD — pick a stronger reranker alongside the embedder decision above* |

Rationale: the local machine runs Ollama on CPU inference (no GPU acceleration detected), so the testing profile intentionally uses a small, already-installed model (`qwen2.5:3b`, 3B parameters — chosen explicitly over the earlier `qwen3:30b` plan for this "basics first" round, see `specs/001-local-chatbot-history/research.md`; `bge-m3` + its matching reranker were also already pulled locally). The production profile is free to use larger, more capable models once real server hardware is available — that choice is explicitly deferred rather than guessed at now.

**Important**: the vector column dimensionality in PostgreSQL (`pgvector`) must match whichever embedding model is active. Changing the embedding model between profiles means either maintaining separate schemas/dimensions per environment, or re-embedding the corpus — this needs to be decided when the production embedder is actually chosen, not before.

## Database

- Name: `RetreviaKentroApplicationDatabase`
- Engine: PostgreSQL + pgvector extension
- Table naming: `RK_{Name}TBL` (e.g. `RK_DocumentsTBL`, `RK_ChunksTBL`, `RK_ConversationsTBL`, `RK_MessagesTBL`) — `RK` for **RetreviaKentro**, the product name. See `CODING-RULES.md` §19.
- Schema managed exclusively through Alembic migrations.

## Multi-tenancy / white-labeling

Single tenant today (We.PLM). The architecture should keep tenant-specific values (branding, example content) in configuration rather than baked into code, so that adding a second tenant later is a configuration change, not a rewrite — but no multi-tenant data isolation (separate schemas, tenant-scoped queries, etc.) is being built until there's an actual second tenant to design against.

## Explicitly out of scope right now

- Authentication/authorization.
- Kafka, Redis, ARQ.
- Live SharePoint/email connectors (manual upload only).
- Multi-tenant data isolation.
- Wiring the Client to the real Orchestrator endpoints (still mock data).
- The document-upload/knowledge-base-management screen.
