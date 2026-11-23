# AGENTS.md

Read [`CONTEXT.md`](./CONTEXT.md) and [`ARCHITECTURE.md`](./ARCHITECTURE.md) before doing anything else in this repository — they explain what this project is, who it's for, and how it's shaped. This file covers how an agent should operate inside it.

## Layout

```text
RetrievalAugmentedGenerationCodebaseArchitecture/
├── CONTEXT.md
├── ARCHITECTURE.md
├── AGENTS.md                                                  (this file)
├── CLAUDE.md
├── RetrievalAugmentedGenerationClientServiceLayerMSC/         (Tauri + React + TypeScript)
│   └── CODING-RULES.md                                        (binding rules for this folder only)
└── RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/   (FastAPI / Python)
    └── CODING-RULES.md                                        (binding rules for this folder only)
```

## Before touching any code

1. Identify which service the task belongs to.
2. If it's the Orchestrator: read the **entire** `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md` file first — not a summary, the whole thing — and follow it exactly. It governs naming, file layout, typing, the Singleton/Assertion/Validator patterns, the `APIResponse` envelope, routing, database conventions, and more.
3. If it's the Client: read the **entire** `RetrievalAugmentedGenerationClientServiceLayerMSC/CODING-RULES.md` file first and follow it exactly. It governs the MSC (Model-Service-Controller) layering, `*Service.ts`/`*Utility.ts`/`*CON.ts` singleton-class conventions, naming suffixes, and the TanStack Query hub pattern.

## Conflicts and ambiguity: always ask the user

Whenever a rule conflicts with another rule, with general best practice, or with anything else — or a situation isn't clearly covered — stop and ask the user which way to go. This overrides any automatic precedence or assumption-tolerance language written inside `CODING-RULES.md` itself (including its own Rule Precedence and Agent Assumption Policy sections). Those sections don't get to resolve anything on their own here; the user decides every time.

## Operating principles

- This project runs fully on-prem: no external LLM/embedding/reranking APIs, no cloud services. Don't introduce one, even "just for testing," without explicit approval.
- No authentication exists yet, by explicit decision — don't add auth scaffolding unprompted.
- Kafka and Redis/ARQ are deferred — don't start building them because they're mentioned in `ARCHITECTURE.md`'s "later" column.
- Models (generation/embedding/reranking) are environment-driven configuration, not hardcoded — see `ARCHITECTURE.md`'s model-tiering table before referencing a model name anywhere.
- Never invent a class, endpoint, table, package, model name, or config value that isn't already established in the repo or explicitly requested. If something's missing, say so and ask — don't guess.
- Prefer the smallest change that satisfies the task. Don't refactor, rename, or reformat things the task didn't ask about.

## Where to look for more

- `CONTEXT.md` — product context, scope, non-goals.
- `ARCHITECTURE.md` — services, data flow, storage, model tiering.
- `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md` — binding backend coding rules.
- `CLAUDE.md` — Claude-specific entry point (same guidance, formatted for Claude Code).

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **RetrievalAugmentedGenerationCodebaseArchitecture** (108 symbols, 118 relationships, 0 execution flows).

> Index stale? Run `node .gitnexus/run.cjs analyze --index-only` from the project root — it auto-selects an available runner. No `.gitnexus/run.cjs` yet? Bootstrap with `npx`, `bunx`, or `pnpm dlx` — e.g. `bunx gitnexus@latest analyze` (npm 11 npx crash; #1939).

## Always Do

- **MUST run impact before editing.** Use `impact({target: "symbolName", direction: "upstream"})` or `node .gitnexus/run.cjs impact "symbolName" --direction upstream --repo .`; report callers, processes, and risk. Never substitute grep for graph analysis.
- **MUST analyze graph changes before committing.** Use `detect_changes({scope: "all"})` (MCP) or `node .gitnexus/run.cjs detect-changes --scope all --repo .` (CLI fallback). `partial: true` or `truncated: true` is not a clean check — a zero means unseen, not unaffected; re-run it. For regression review: `detect_changes({scope: "compare", base_ref: "main"})` or `node .gitnexus/run.cjs detect-changes --scope compare --base-ref "main" --repo .`.
- MUST warn on HIGH/CRITICAL `risk` pre-edit; never use `riskSharedAxes` to waive a HIGH/CRITICAL `risk` warning. Compare File/symbol: MCP File omits axes; Graph-RAG expands File.
- **MUST treat `risk: UNKNOWN` as unresolved, not as low.** An empty caller set is not evidence the symbol is unused — it can also mean the callers are not resolvable by the index (plain-object property access, dynamic dispatch, cross-language calls). `impact` pairs `UNKNOWN` with a `riskNote` saying so. Confirm with a text search before treating the symbol as safe to change or delete; do not proceed on the strength of a zero.
- **MUST use `query({search_query: "concept"})` for concepts/flows, `context({name: "symbolName"})` for a named symbol, or `impact` for blast radius, on read-only callers, dependencies, imports, or execution flow.** Graph first; text search only for empty/`UNKNOWN`/literals.
- For security review, `explain({target: "fileOrSymbol"})` lists taint findings (source→sink flows; needs `analyze --pdg`).

## Never Do

- NEVER edit a function, class, or method before MCP/CLI impact analysis.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis, and never read `UNKNOWN` as an all-clear — it means the walk could not answer, which is the one verdict that requires confirming by other means.
- NEVER rename symbols with find-and-replace — use `rename` which understands the call graph.
- NEVER commit before MCP/CLI graph change analysis.

## Resources

| Resource | Use for |
| --- | --- |
| `gitnexus://repo/RetrievalAugmentedGenerationCodebaseArchitecture/context` | Codebase overview, check index freshness |
| `gitnexus://repo/RetrievalAugmentedGenerationCodebaseArchitecture/clusters` | All functional areas |
| `gitnexus://repo/RetrievalAugmentedGenerationCodebaseArchitecture/processes` | All execution flows |
| `gitnexus://repo/RetrievalAugmentedGenerationCodebaseArchitecture/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
| --- | --- |
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
