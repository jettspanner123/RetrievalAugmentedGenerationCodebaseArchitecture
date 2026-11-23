# Context

## What this is

**RetreviaKentro** — a fully on-prem Retrieval Augmented Generation (RAG) system that answers questions over a company knowledge base. No external APIs are used anywhere in the pipeline — LLM generation, embeddings, reranking, the database, and (eventually) caching/messaging all run in-house, on hardware the company controls.

## Who it's for

**Initial pilot tenant: We.PLM.** The system is being built for We.PLM's internal knowledge base first, but it is being designed to be **white-labeled** later — other tenants/brands should be addable without re-architecting. Concretely, that means: anything We.PLM-specific (branding, example content, tenant identifiers) is meant to live in a clearly isolated "Tenant Configuration" surface, not scattered through code or architecture decisions.

## What problem it solves

We.PLM employees need to ask natural-language questions and get answers grounded in the company's own documents — policies, product/engineering docs, exported records, scanned paperwork, emails, SharePoint exports, etc. — instead of manually searching through scattered files across formats and systems.

## Current phase

This is a **fresh project, pre-code**. Nothing has been implemented yet beyond:
- A default-scaffolded Tauri + React + TypeScript desktop client (`RetrievalAugmentedGenerationClientServiceLayerMSC`), which is **not being touched right now** — it exists for later use as a manual knowledge-base management and chat UI, and is currently just the Tauri template.
- A FastAPI backend (`RetrievalAugmentedGenerationOrchestratorServiceLayerMSC`) that is about to be built out, governed by its own `CODING-RULES.md`.

There is no authentication at this stage, no multi-tenant isolation implemented yet (single pilot tenant: We.PLM), and no live data connectors — all content enters the system via manual upload.

## Who uses it, and how (today vs. later)

- **Today**: a single person (the builder) testing locally — uploading documents through the (future) Tauri desktop UI and asking questions against them, running entirely on a laptop with Ollama.
- **Later**: the Orchestrator moves to a dedicated, more powerful server (swapping in larger local models — see `ARCHITECTURE.md`), and the Client becomes the real knowledge-base management + chat tool for We.PLM staff.

## Knowledge base content

All of the following are in scope for ingestion, uploaded manually through the future Tauri UI (no live connectors/crawlers yet):

- PDF documents
- Markdown files
- Word / Office documents
- Images (photos, diagrams, screenshots)
- Scanned documents (image-based, requiring OCR)
- SharePoint exports
- Emails
- Database record exports

## Non-goals (for now)

- No authentication/authorization.
- No Kafka, no Redis/ARQ — deferred to a later phase once there's an actual need for async job decoupling or multi-service messaging.
- No live SharePoint/email API integrations — manual upload only.
- No changes to the Tauri Client — it stays exactly as scaffolded until its own build phase begins.
- No public-facing deployment — this is an internal, on-prem tool.

## Related documents

- [`ARCHITECTURE.md`](./ARCHITECTURE.md) — system shape, services, data flow, model tiering.
- [`AGENTS.md`](./AGENTS.md) — how an AI coding agent should operate in this repo.
- [`CLAUDE.md`](./CLAUDE.md) — Claude-specific entry point, pointing at the above.
- [`RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md`](./RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md) — binding coding rules for the FastAPI backend.
