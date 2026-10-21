# Graph Report - RetrievalAugmentedGenerationCodebaseArchitecture  (2026-10-19)

## Corpus Check
- Corpus is ~14,637 words - fits in a single context window. You may not need a graph.

## Summary
- 166 nodes · 211 edges · 15 communities (10 shown, 5 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 6 edges (avg confidence: 0.88)
- Token cost: 172,554 input · 0 output

## Community Hubs (Navigation)
- GitNexus Skills Reference
- Client Dependencies & Entry
- TypeScript Compiler Config
- Orchestrator Coding Rules
- Tauri App Configuration
- Project Context & Scope
- TypeScript Node Config
- RAG Pipeline Architecture
- Client Dev Dependencies
- Tauri Capabilities Config
- Client Package Identity

## God Nodes (most connected - your core abstractions)
1. `CODING-RULES.md (Orchestrator binding coding rules)` - 20 edges
2. `GitNexus Guide Skill` - 18 edges
3. `compilerOptions` - 16 edges
4. `GitNexus CLI Commands Skill` - 15 edges
5. `AGENTS.md (agent operating instructions)` - 15 edges
6. `CLAUDE.md (Claude-specific entry point)` - 14 edges
7. `Impact Analysis with GitNexus Skill` - 8 edges
8. `Refactoring with GitNexus Skill` - 7 edges
9. `compilerOptions` - 6 edges
10. `Debugging with GitNexus Skill` - 6 edges

## Surprising Connections (you probably didn't know these)
- `GitNexus — Code Intelligence generated block` --semantically_similar_to--> `Risk levels (d=1/2/3, LOW/MEDIUM/HIGH/CRITICAL/UNKNOWN)`  [INFERRED] [semantically similar]
  AGENTS.md → .claude/skills/gitnexus-impact-analysis/SKILL.md
- `Operating principles (on-prem only, no auth, deferred Kafka/Redis)` --semantically_similar_to--> `Minimal-Change Rule`  [INFERRED] [semantically similar]
  AGENTS.md → RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md
- `Operating principles (on-prem only, no auth, deferred Kafka/Redis)` --semantically_similar_to--> `No-Hallucination Rules`  [INFERRED] [semantically similar]
  AGENTS.md → RetrievalAugmentedGenerationOrchestratorServiceLayerMSC/CODING-RULES.md
- `Bind-repository-first pattern` --conceptually_related_to--> `Impact Analysis with GitNexus Skill`  [AMBIGUOUS]
  .claude/skills/gitnexus-debugging/SKILL.md → .claude/skills/gitnexus-impact-analysis/SKILL.md
- `AGENTS.md (agent operating instructions)` --references--> `Tauri + React + TypeScript scaffold README`  [EXTRACTED]
  AGENTS.md → RetrievalAugmentedGenerationClientServiceLayerMSC/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Controller Pattern Composition (DI + Assertion + APIResponse + RouteFactory)** — retrievalaugmentedgenerationorchestratorservicelayermsc_coding_rules_dependency_injection_rule, retrievalaugmentedgenerationorchestratorservicelayermsc_coding_rules_assertion_pattern, retrievalaugmentedgenerationorchestratorservicelayermsc_coding_rules_apiresponse_envelope, retrievalaugmentedgenerationorchestratorservicelayermsc_coding_rules_route_factory [EXTRACTED 0.90]
- **RAG Project Documentation Hierarchy** — context_context_md, architecture_architecture_md, agents_agents_md, claude_claude_md [EXTRACTED 0.90]
- **GitNexus Skill Suite** — _claude_skills_gitnexus_cli_skill_gitnexuscli_skill, _claude_skills_gitnexus_exploring_skill_gitnexusexploring_skill, _claude_skills_gitnexus_debugging_skill_gitnexusdebugging_skill, _claude_skills_gitnexus_impact_analysis_skill_gitnexusimpactanalysis_skill, _claude_skills_gitnexus_refactoring_skill_gitnexusrefactoring_skill, _claude_skills_gitnexus_guide_skill_gitnexusguide_skill [EXTRACTED 0.85]

## Communities (15 total, 5 thin omitted)

### Community 0 - "GitNexus Skills Reference"
Cohesion: 0.11
Nodes (32): analyze command (build/refresh index), clean command (delete index), GitHub Issue #1939 (npm 11 npx crash), GitNexus CLI Commands Skill, list command (show indexed repos), --pdg flag (taint/CDG/REACHING_DEF layers), status command (check index freshness), Index storage env vars (GITNEXUS_STORAGE_PATH/ROOT/CONTENT_RETENTION) (+24 more)

### Community 1 - "Client Dependencies & Entry"
Cohesion: 0.07
Nodes (25): react, react-dom, @tauri-apps/api, @tauri-apps/cli, @tauri-apps/plugin-opener, @types/react, @types/react-dom, typescript (+17 more)

### Community 2 - "TypeScript Compiler Config"
Cohesion: 0.11
Nodes (18): compilerOptions, allowImportingTsExtensions, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+10 more)

### Community 3 - "Orchestrator Coding Rules"
Cohesion: 0.12
Nodes (9): APIResponse[T] envelope, Assertion pattern (per-feature request validation), CODING-RULES.md (Orchestrator binding coding rules), DTO/Entity separation rule, Feature Architecture structure (Controller/Services/Assertion/Models), PascalCase naming conventions + abbreviation allowlist, ApplicationRouteFactory (no hardcoded routes), Singleton pattern rule (+1 more)

### Community 4 - "Tauri App Configuration"
Cohesion: 0.11
Nodes (17): app, security, windows, build, beforeBuildCommand, beforeDevCommand, devUrl, frontendDist (+9 more)

### Community 5 - "Project Context & Scope"
Cohesion: 0.32
Nodes (5): Client Service (Tauri + React scaffold, untouched), CONTEXT.md (product context), We.PLM pilot tenant / white-labeling goal, App entry index.html (Vite root mount), Tauri + React + TypeScript scaffold README

### Community 6 - "TypeScript Node Config"
Cohesion: 0.25
Nodes (7): compilerOptions, allowSyntheticDefaultImports, composite, module, moduleResolution, skipLibCheck, include

### Community 7 - "RAG Pipeline Architecture"
Cohesion: 0.43
Nodes (6): Database: retrieval_augmented_generation + RAG_{Name}TBL tables, Generation step (grounded prompt -> local LLM via Ollama), Hybrid retrieval (vector + full-text + metadata filters + rerank), Ingestion pipeline (parse -> OCR -> chunk -> embed -> store), Orchestrator Service (FastAPI backend), Database rules (RAG_{Name}TBL, Alembic, pgvector Vector type)

### Community 8 - "Client Dev Dependencies"
Cohesion: 0.29
Nodes (7): devDependencies, @tauri-apps/cli, @types/react, @types/react-dom, typescript, vite, @vitejs/plugin-react

### Community 9 - "Tauri Capabilities Config"
Cohesion: 0.33
Nodes (5): description, identifier, permissions, $schema, windows

## Ambiguous Edges - Review These
- `Bind-repository-first pattern` → `Impact Analysis with GitNexus Skill`  [AMBIGUOUS]
  .claude/skills/gitnexus-impact-analysis/SKILL.md · relation: conceptually_related_to

## Knowledge Gaps
- **25 isolated node(s):** `@tauri-apps/plugin-opener`, `@types/react`, `@types/react-dom`, `typescript`, `@tauri-apps/cli` (+20 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 97 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CODING-RULES.md (Orchestrator binding coding rules)` connect `Orchestrator Coding Rules` to `GitNexus Skills Reference`, `Project Context & Scope`, `RAG Pipeline Architecture`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **What connects `@tauri-apps/plugin-opener`, `@types/react`, `@types/react-dom` to the rest of the system?**
  _25 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `GitNexus Skills Reference` be split into smaller, more focused modules?**
  _Cohesion score 0.1140819964349376 - nodes in this community are weakly interconnected._
- **Why does `AGENTS.md (agent operating instructions)` connect `GitNexus Skills Reference` to `Orchestrator Coding Rules`, `Project Context & Scope`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Should `Client Dependencies & Entry` be split into smaller, more focused modules?**
  _Cohesion score 0.07258064516129033 - nodes in this community are weakly interconnected._
- **Should `TypeScript Compiler Config` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Bind-repository-first pattern` and `Impact Analysis with GitNexus Skill`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._