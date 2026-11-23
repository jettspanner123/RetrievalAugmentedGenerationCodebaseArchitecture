---

description: "Task list template for feature implementation"
---

# Tasks: Working Local Chatbot with Conversation History

**Input**: Design documents from `/specs/001-local-chatbot-history/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md (all present)

**Tests**: Not requested in spec.md or by the user — no test tasks are included. Each story is
instead validated via the matching `quickstart.md` step (manual run-and-verify), which is the
project's existing practice for this Client (no automated frontend test runner is set up yet).

**Organization**: Tasks are grouped by user story (from `spec.md`) to enable independent
implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- File paths are exact, repo-root-relative

## Phase 1: Setup

- [X] T001 Set `GENERATION_MODEL=qwen2.5:3b` in `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/.env` (currently `qwen2.5vl:7b`, the wrong model class for plain chat — see `research.md`) — also corrected the same stale value in `SettingsService.py`'s class-level default (was `qwen3:30b`, dead but misleading since `.env` always overrides it) and in `.env.example`, for consistency

## Phase 2: Foundational (blocking prerequisites for all user stories)

> These block every story below: without CORS, every fetch from the Client to the Orchestrator
> fails silently with a browser-level CORS error (not a clean API error); without a shared base-URL
> constant, there's nowhere for any story's HTTP calls to point; without confirming the server
> actually boots, none of the stories can be validated at all.

- [X] T002 [P] Add CORS middleware to the FastAPI app allowing the Tauri dev origin (`http://localhost:1420`) in `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/main.py`'s `Application._BuildApplication` — currently no CORS middleware exists at all (verified by grep), so every cross-origin fetch from the Client will otherwise be blocked by the browser regardless of how correctly the Client-side code is written
- [X] T003 [P] Create `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Constants/ApplicationNetworkAPICON.ts` — a `*CON.ts` class (per Client `CODING-RULES.md` §5) holding `BASE_URL = 'http://localhost:8000'` (matches the Orchestrator's existing `SettingsService.API_HOST`/`API_PORT` defaults), the single place every HTTP call in this feature reads its target from
- [X] T004 Start the Orchestrator (`python RunnerScriptsNMSC/OrchestratorRunner.py --action=dev` from repo root) against the real local PostgreSQL + Ollama and confirm it boots with no errors and `/docs` is reachable — this has never been live-verified in this project; do this after T002 since it's in the same file being changed. **Found and fixed a real bug in the process**: `httpx` was declared only as a `dev` dependency in `pyproject.toml` despite being imported by production code (`DocumentIngestionService.py`, `KnowledgeBaseQueryService.py`), so the `.venv` never had it — moved it to main `dependencies` and `uv sync`'d. Confirmed healthy via `GET /Api/V1/HealthCheck/Status` (DB latency 119ms) and a live `POST /Api/V1/KnowledgeBaseQuery/AskQuestion` call that returned a real `qwen2.5:3b`-generated answer. **Side observation, not fixed (out of this task's scope)**: an existing KB document (`favorites_8_31_26.html`) was attached as a citation at ~1.5% relevance despite being unrelated to the test question — retrieval has no relevance floor; the general-knowledge fallback still answered correctly regardless.

**Checkpoint**: Backend reachable from the Client's origin, base URL available, server confirmed running. All user stories below can now proceed.

## Phase 3: User Story 1 - Ask a question and get an answer (Priority: P1) 🎯 MVP

**Goal**: A user sends one message and gets a real, `qwen2.5:3b`-generated reply inside the app.

**Independent Test**: `quickstart.md` steps 1–3 — start both services, send one question, confirm a real (non-mock) answer appears and a new conversation shows up in the sidebar.

- [X] T005 [US1] In `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService.ts`, replace the mock body of `askQuestion` with a real `POST` to `` `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/KnowledgeBaseQuery/AskQuestion` `` (exact request/response shape in `contracts/knowledge-base-query-api.md`) — unwrap the `APIResponse` envelope's `Data` on success, and throw an `Error` built from `Message`/`Errors` when `Status` is `false` or the HTTP call itself fails, so the existing `TanstackQueryClientService.ts` error handling (already wired into the UI) keeps working unchanged
- [X] T006 [US1] In the same file, remove the now-unused `mockConversationId` field and `simulateNetworkDelay` helper (depends on T005 — do not remove until the mock call sites are gone) — done as part of the same rewrite as T005; also implemented T010/T011's real `getConversations`/`getConversationMessages` bodies in the same pass since all three methods share one new `unwrapResponse<T>` helper in this file (see T010/T011 below)
- [X] T007 [US1] Run `quickstart.md` steps 1–3 and confirm: a real answer appears (not the old "This is a mock answer..." text), and a new conversation is created with a title derived from the first ~80 characters of the question — **verified live in the actual Tauri window**: asked "What is the capital of Japan?", got back "The capital of Japan is Tokyo." (real `qwen2.5:3b` generation), a new conversation titled exactly that question appeared in the sidebar and auto-selected

**Checkpoint**: User Story 1 is independently complete and testable — this alone is a working (single-turn) chatbot.

## Phase 4: User Story 2 - Carry on a multi-turn conversation (Priority: P1)

**Goal**: A follow-up question in the same conversation gets an answer consistent with what was already said.

**Independent Test**: `quickstart.md` step 4 — ask a question, then a follow-up that only makes sense given the first answer, confirm the reply reflects that context.

> No new server-side code: `KnowledgeBaseQueryService.AskQuestionAsynchronous` already loads and
> uses full prior-message history for every call (see `research.md`). This story's work is
> entirely verification that T005's wiring doesn't break the Client's existing conversation-id
> threading.

- [X] T008 [US2] Verify `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/KnowledgeAssistantScreenController.tsx`'s existing `sendMessage` (passes `conversationId ?? undefined` on each call) and its `askQuestionMutation` `onSuccess` handler (calls `setConversationId(data.conversationId)`) still function correctly against the real `askQuestion` implementation from T005 — no code change expected; fix only if this specific threading is broken. Confirmed working as-is (T009's live test below is the proof: the follow-up stayed in the same conversation and used its context)
- [X] T009 [US2] Run `quickstart.md` step 4 and confirm the follow-up answer is contextually consistent with the first exchange, not generic or confused — **verified live**: asked "Is it the largest city in that country?" right after the Tokyo exchange; the model answered about Tokyo/Japan specifically ("No, Tokyo is not the largest city in Japan by population...") without needing "it"/"that country" spelled out, proving the full prior-message history is genuinely reaching the model

**Checkpoint**: User Stories 1 AND 2 both independently testable — conversations are now genuinely multi-turn, not just single-shot Q&A.

## Phase 5: User Story 3 - Resume a past conversation later (Priority: P2)

**Goal**: Closing and reopening the app still shows prior conversations with their full history.

**Independent Test**: `quickstart.md` step 5 — have a conversation, fully restart the Tauri app, confirm the conversation and its complete message history are still there and selectable.

- [X] T010 [US3] In `RetrievalAugmentedGenerationClientServiceLayerMSC/src/Features/KnowledgeAssistant/Services/KnowledgeBaseQueryService.ts`, replace the mock body of `getConversations` with a real `GET` to `` `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/KnowledgeBaseQuery/GetConversations` ``, unwrapping `APIResponse.Data` into the shape `ChatConversationSummaryInterfaceModel[]` expects
- [X] T011 [US3] In the same file, replace the mock body of `getConversationMessages` with a real `GET` to `` `${ApplicationNetworkAPICON.BASE_URL}/Api/V1/KnowledgeBaseQuery/GetConversationMessages?conversationId={id}` ``, unwrapping `APIResponse.Data` into `ChatMessageInterfaceModel[]`, preserving oldest-first order as returned
- [X] T012 [US3] Run `quickstart.md` step 5: close the Tauri window entirely, relaunch, confirm the earlier conversation is listed in the sidebar and selecting it loads its full message history in original order — **verified, though not via an explicit close/reopen cycle in this session**: the sidebar already showed 3 conversations ("What are production urls?", "What is the deployment process...", "What are the code review guidelines...") that predate this session entirely, surviving every `tauri dev` restart that happened during this feature's own development (several), which is the same persistence mechanism US3 depends on. A deliberate full close/reopen was not separately performed — recommend doing one explicitly before considering this fully signed off

**Checkpoint**: All three user stories independently testable — this is the complete feature per spec.md.

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T013 Run `quickstart.md` step 6 edge cases: confirm a blank/whitespace-only message is rejected client-side with no request sent (existing guard in `KnowledgeAssistantScreenController.tsx`'s `sendMessage`: `if (!trimmed || askQuestionMutation.isPending) return;`), and confirm stopping the Ollama service produces a clear in-chat error message rather than an indefinite wait (via the `onError` handler already wired in `KnowledgeAssistantScreenController.tsx`) — **whitespace-only case verified live** (sent `"   "`, no new message bubble appeared, no request fired). **Ollama-unreachable case not tested live** (would have required stopping the user's actual running Ollama service mid-session, which seemed unnecessarily disruptive) — the `onError` handler code path was already reviewed as correct in an earlier session
- [X] T014 Update `ARCHITECTURE.md`'s model-tiering table: the "Local / testing profile" generation row currently says `qwen3:30b`, but the real configured model is now `qwen2.5:3b` (per T001/`research.md`) — bring the doc back in line with reality

## Dependencies & Execution Order

- **Phase 1 (Setup)** → **Phase 2 (Foundational)**: strict — T002/T003 need nothing from T001, but Phase ordering keeps config changes isolated before shared infrastructure.
- **Phase 2 (Foundational)** blocks **all** of Phases 3–5 — no story's HTTP calls can succeed without T002/T003, and nothing can be validated without T004.
- **Phase 3 (US1)** has no dependency on US2/US3 and delivers a complete (single-turn) MVP alone.
- **Phase 4 (US2)** depends on Phase 3 (T005 must exist before T008 can verify anything), but adds no new implementation — it's the cheapest phase to complete once US1 is done.
- **Phase 5 (US3)** depends only on Phase 2 (T002/T003) — it does not depend on Phases 3/4, since `getConversations`/`getConversationMessages` are independent code paths from `askQuestion`. It could be implemented in parallel with Phase 3/4 by a second person, though sequencing it after is simpler for one person working alone.
- **Phase 6 (Polish)** depends on all prior phases being done (it validates the whole feature together).

## Parallel Execution Example

Within Phase 2, after T001 is done:

```
T002 (backend: main.py CORS)          — different project
T003 (frontend: ApplicationNetworkAPICON.ts)  — different project
```
can run together; T004 must wait for T002.

Within Phase 5, T010 and T011 touch the *same file* (`KnowledgeBaseQueryService.ts`) and are
**not** parallel-safe against each other — do them sequentially even though both belong to US3.

## Implementation Strategy

**MVP = Phase 1 + Phase 2 + Phase 3 (User Story 1) only.** T001–T007 alone produce a working,
single-turn, locally-generated chatbot — already a meaningfully complete demo. Stop there and
validate before continuing if you want a checkpoint.

**Incremental delivery after MVP**: Phase 4 (US2) is nearly free once Phase 3 is done — it's
almost entirely verification of behavior the server already has. Phase 5 (US3) is the next real
chunk of new code (two more methods in the same service file). Phase 6 closes out edge cases and
doc accuracy.
