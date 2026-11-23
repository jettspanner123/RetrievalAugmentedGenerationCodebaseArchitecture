# RetreviaKentro Client Coding Style & Architecture Specification

> **Version**: 1.0.0
> **Target Package**: `RetrievalAugmentedGenerationClientServiceLayerMSC`
> **Provenance**: Ported from PLM Infrastructure Register's client architecture (`PLMInfrastructureRegisterClientServiceLayerMSC/CODING-RULES.md`), which is itself adapted from AssetSphere's canonical client pattern. This project's own direct frontend reference is PLM Infrastructure Register's `ChatAssistantSharedComponent` — the knowledge assistant screen here is a reskinned, full-screen port of it (see `Features/KnowledgeAssistant/KnowledgeAssistantScreenController.tsx`'s own provenance note for exactly what changed and why).

---

## 0. Workflow Rules

- **Research before writing code**: Before writing any new client code, check whether PLM Infrastructure Register's client already ships an equivalent pattern first. This project's conventions are meant to replicate what that project (and, transitively, AssetSphere/SignForge) already ship, not invent something new.
- **Ask when a pattern isn't covered**: If a coding pattern is encountered that this file doesn't explicitly cover, ask the user what to do instead of guessing. This file will not have an explicit rule for every situation — surface the gap rather than picking silently.
- **Reuse a component before writing new code**: Before writing any new UI code, check whether an existing component already covers the need. Reuse it, or adapt it slightly, if it reasonably fits. Only write genuinely new code when nothing fits — and when that happens, the new code must itself be a proper standalone component (e.g. a `*SharedComponent.tsx`), never loose JSX duplicated inline inside a screen controller or another component.

---

## 1. Architectural Philosophy: The MSC (Model-Service-Controller) Pattern

This client enforces a strict, modular **Model-Service-Controller (MSC)** architecture across the React 19 + TypeScript frontend. Every component, service, constant, and utility operates under explicit layer boundaries to ensure complete code splitting, zero circular dependencies, and deterministic behavior.

```
   ┌────────────────────────────────────────────────────────────────────────┐
   │                                                                        │
   │   ROUTER LAYER (src/Router/ & src/Routes/*ScreenRoute.tsx)             │
   │   • Route definitions, access guards, URL parameters                   │
   │                               │                                        │
   │                               ▼                                        │
   │   CONTROLLER LAYER (src/Features/*/ & *ModalController.tsx)            │
   │   • Screen state, form validation, event handling, view orchestration │
   │                               │                                        │
   │                               ▼                                        │
   │   SERVICE LAYER (src/Services/ & src/Features/*/Services/)             │
   │   • Singleton classes (ClassName.current), HTTP APIs, TanStack Query   │
   │                               │                                        │
   │                               ▼                                        │
   │   MODEL & TYPE LAYER (src/Types/*Type.ts & DTOs)                       │
   │   • Pure TypeScript interfaces, enums, discriminated unions            │
   │                                                                        │
   │   SHARED COMPONENT LAYER (src/Shared/Components/*SharedComponent.tsx)  │
   │   • Pure reusable presentation controls, buttons, modals, dropdowns    │
   │                                                                        │
   └────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Directory Topology & Folder Hierarchy

All client codebase files reside inside `RetrievalAugmentedGenerationClientServiceLayerMSC/src/` structured strictly as follows:

```
RetrievalAugmentedGenerationClientServiceLayerMSC/src/
├── Constants/                  # Global application constants (ending in *CON.ts)
│   ├── ApplicationRouteCON.ts
│   ├── ApplicationThemeCON.ts
│   ├── ApplicationUserPreferenceKeyCON.ts
│   └── TanstackQueryKeysCON.ts
├── Features/                   # Feature modules (Domain-driven vertical slices)
│   └── KnowledgeAssistant/
│       ├── KnowledgeAssistantScreenController.tsx
│       └── Services/
│           └── KnowledgeBaseQueryService.ts
├── Models/                     # Isolated Models, Enums, Interfaces, and Type definitions
│   ├── [Name]InterfaceModel.ts # One Interface per file (*InterfaceModel.ts)
│   └── [Name]TypeModel.ts      # One Type alias per file (*TypeModel.ts)
├── Routes/                     # Screen route wrappers (ending in *ScreenRoute.tsx)
│   └── KnowledgeAssistantScreenRoute.tsx
├── Router/                     # Central application router & navigation shells
│   └── ApplicationRouter.tsx
├── Services/                   # Global cross-cutting singleton services
│   └── TanstackQueryClientService.ts
├── Shared/                     # Reusable design system components (*SharedComponent.tsx)
│   └── Components/
│       ├── MarkdownMessageSharedComponent.tsx
│       └── ThemeToggleSharedComponent.tsx
├── Store/                      # Global Zustand client reactive state stores (none yet - no state has needed one so far; add when one does, following §9's pattern)
├── Types/                      # Isolated global TypeScript type definitions (*Type.ts)
└── Utilities/                  # Pure utility singletons (*Utility.ts) - APP-WIDE, usable by any feature
    ├── ApplicationThemeUtility.ts
    └── ApplicationUserPreferenceUtility.ts
```

**Utility vs. Helper** — both are singleton classes (`ClassName.current`) returning plain data, never JSX, and both exist specifically because this logic doesn't belong on a `*CON.ts` (pure constant data, no methods) or inline in a screen controller (orchestration, not derived-data logic). The only difference is scope:

- **`Utilities/[Name]Utility.ts`** — general-purpose, usable by any feature. Nothing about the logic itself is tied to one feature's own domain model.
- **`Features/[Feature]/Helpers/[Name]Helper.ts`** — feature-specific, operating on one feature's own domain data and meaningless outside it. Lives inside that feature's folder as a sibling to its own `Components/`/`Services/`, the same way `Features/[Feature]/Constants/` already does for that feature's own constant data.

---

## 3. Strict File & Symbol Naming Invariants

Every file, class, component, and type **MUST** adhere to strict suffix and case rules:

```
┌───────────────────────────┬───────────────────────────────┬──────────────────────────────────────────┐
│ Architectural Role        │ File Name Pattern             │ Export Type & Suffix Standard            │
├───────────────────────────┼───────────────────────────────┼──────────────────────────────────────────┤
│ Screen Controller         │ [Name]ScreenController.tsx    │ export default function [Name]Screen...  │
│ Modal / Dialog Controller │ [Name]ModalController.tsx     │ export default function [Name]Modal...   │
│ Screen Route Wrapper      │ [Name]ScreenRoute.tsx         │ export default function [Name]ScreenRoute│
│ Shared UI Component       │ [Name]SharedComponent.tsx     │ export default function [Name]SharedComp │
│ Constant Class            │ [Name]CON.ts                  │ export default class [Name]CON           │
│ Service Singleton         │ [Name]Service.ts              │ export default class [Name]Service       │
│ Utility Singleton         │ [Name]Utility.ts              │ export default class [Name]Utility       │
│ Helper Singleton          │ [Name]Helper.ts               │ export default class [Name]Helper        │
│ Enum Model Definition     │ [Name]EnumModel.ts            │ export enum [Name]EnumModel (1 per file) │
│ Interface Model Definition│ [Name]InterfaceModel.ts       │ export interface [Name]InterfaceModel    │
│ Type Model Definition     │ [Name]TypeModel.ts            │ export type [Name]TypeModel              │
│ Type Definition (Legacy)  │ [Name]Type.ts                 │ export interface / type / enum [Name]    │
│ Zustand State Store       │ [Name]Store.ts                │ const use[Name]Store = create(...)       │
└───────────────────────────┴───────────────────────────────┴──────────────────────────────────────────┘
```

### Case Conventions
- **PascalCase**: File names, React Components, TypeScript Interfaces, Classes, Types, Enums.
- **camelCase**: Function names, hook names (`useAskQuestionMutation`), instance methods, variable names, object properties.
- **UPPER_SNAKE_CASE**: Constant class properties (`ApplicationRouteCON.KNOWLEDGE_ASSISTANT`), localStorage keys (`'THEME_PREFERENCE'`), action types.

### Abbreviations

Prefer complete, fully-spelled words over abbreviations in file, component, and symbol names (e.g. `Database`, not `Db`).

This rule governs code identifiers, file names, and folder names only. It does not apply to user-facing text (UI labels, displayed field names).

The only recognized abbreviations are the following explicitly-approved application-wide terms, which must always be written in full capitals rather than a single leading capital:

- `EN` — Environment
- `IP` — Internet Protocol
- `DNS` — Domain Name System
- `URL` — Uniform Resource Locator
- `SMTP` — Simple Mail Transfer Protocol
- `OS` — Operating System
- `VM` — Virtual Machine
- `DBA` — Database Administrator
- `SLA` — Service Level Agreement
- `RK` — RetreviaKentro, this project's product name
- `RAG` — Retrieval Augmented Generation (the technique this project implements)
- `LLM` — Large Language Model

Do not introduce a new abbreviation without first adding it to this list.

---

## 4. Class-Based Singleton Service Architecture

All services, helpers, and utilities (except React functional components and Zustand hooks) **MUST** be defined as classes exposing a public static `current` singleton instance.

```typescript
// 1. Definition (src/Utilities/ApplicationThemeUtility.ts)
export default class ApplicationThemeUtility {
  public static current: ApplicationThemeUtility = new ApplicationThemeUtility();

  public getSavedTheme(): string {
    // ...
  }
}

// 2. Consumption in Controllers
import ApplicationThemeUtility from '../Utilities/ApplicationThemeUtility';

ApplicationThemeUtility.current.getSavedTheme();
```

---

## 5. Constant & Configuration Classes (`*CON.ts`)

### Invariant Rules
1. **Zero Magic Strings & Zero Inline Static Arrays**: No static lists of options, tab configurations, route paths, or localStorage key strings may reside inline in component or controller files. They must be declared in a dedicated constant class ending in `*CON.ts`.
2. **ALL CAPS Keys & Storage Values**: Constant properties and their assigned string values for storage keys must be in `ALL_CAPS`.
3. **Class Structure**: Constant classes must declare all properties as `public static readonly`.

```typescript
// Definition (src/Constants/ApplicationRouteCON.ts)
export default class ApplicationRouteCON {
  public static readonly KNOWLEDGE_ASSISTANT: string = '/';
}
```

---

## 6. TypeScript & Typing Standards (The Strict Zero-`any` Policy)

### 1. Zero `any` Invariant
The use of `any` is strictly prohibited throughout the codebase. Use exact interfaces, union types, discriminated unions, generic type parameters, or `unknown` with type narrowing.

### 2. Explicit Component Signatures & JSX Return Types
Every React functional component must have:
1. An exported Props interface named `[ComponentName]Props`.
2. An explicit return type of `React.JSX.Element` (or `React.JSX.Element | null`).

### 3. Isolated Global Type Files (`src/Types/*Type.ts`)
- Every global data model must be declared in its own isolated file in `src/Types/` ending in `*Type.ts`.
- Monolithic `types.ts` files are strictly forbidden.

### 4. Isolated Model Files in `src/Models/` (One Definition Per File Invariant)
- **Zero Raw Strings for State Options / Modes**: Whenever state represents discrete modes, options, tabs, or statuses, TypeScript `enum` models must be used instead of raw string literals or string unions.
- **Strict Single-Definition-Per-File**: Each enum, interface, or type alias must reside in its own isolated file inside `src/Models/`:
  - **Enums**: Must end with `*EnumModel.ts` and declare `export enum [Name]EnumModel` (one enum per file).
  - **Interfaces**: Must end with `*InterfaceModel.ts` and declare `export interface [Name]InterfaceModel` (one interface per file).
  - **Type Aliases / Unions**: Must end with `*TypeModel.ts` and declare `export type [Name]TypeModel` (one type alias per file).

---

## 7. Component Hierarchy & Controller Roles

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ 1. SCREEN CONTROLLERS (src/Features/*/[Name]ScreenController.tsx)           │
│    • Serves as the top-level state orchestrator for a primary route.        │
│    • Fetches data via TanStack Query hooks.                                 │
│    • Manages active filters, search text, selections, and modal state.      │
│                                                                             │
│ 2. MODAL CONTROLLERS (src/Features/*/Components/[Name]ModalController.tsx)  │
│    • Encapsulates complete dialog lifecycle, validation, and multi-steps.   │
│                                                                             │
│ 3. SCREEN ROUTES (src/Routes/[Name]ScreenRoute.tsx)                         │
│    • Clean, zero-logic entrypoint wrappers mapped directly in the router.   │
│                                                                             │
│ 4. SHARED COMPONENTS (src/Shared/Components/[Name]SharedComponent.tsx)      │
│    • Pure, highly reusable UI controls adhering to the design system.      │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 8. TanStack Query Hub & Client Services Integration

All server state communication is managed via a centralized singleton hub `TanstackQueryClientService.ts` to enforce uniform query caching, retry strategies, and automatic cache invalidation.

```typescript
// 1. Central Query Hub Structure (src/Services/TanstackQueryClientService.ts)
export default class TanstackQueryClientService {
  public static current = new TanstackQueryClientService();

  public readonly knowledgeAssistant = {
    useAskQuestionMutation: (options?: MutationOptions) => {
      const queryClient = useQueryClient();
      return useMutation({
        mutationFn: (request: AskQuestionRequestInterfaceModel) =>
          KnowledgeBaseQueryService.current.askQuestion(request),
        onSuccess: async (data) => {
          await queryClient.invalidateQueries({
            queryKey: TanstackQueryKeysCON.KNOWLEDGE_BASE_CONVERSATIONS,
          });
          options?.onSuccess?.(data);
        },
      });
    },
  };
}

// 2. Consumption in Screen Controllers
const askQuestionMutation =
  TanstackQueryClientService.current.knowledgeAssistant.useAskQuestionMutation();
```

Feature-specific services (e.g. `KnowledgeBaseQueryService`) live under `Features/[Feature]/Services/` and are called only from the central hub above — never directly from a controller.

---

## 9. Zustand Reactive State Stores (`*Store.ts`)

Global client-only reactive state is managed in `src/Store/` using Zustand, following the same pattern as this project's sibling apps:

```typescript
import { create } from 'zustand';

interface ExampleStateStoreInterface {
  value: string | null;
  setValue: (value: string | null) => void;
}

const useExampleStateStore = create<ExampleStateStoreInterface>((set) => ({
  value: null,
  setValue: (value) => set({ value }),
}));

export default useExampleStateStore;
```

No store exists yet in this project — only introduce one when a genuine cross-component reactive state need arises (today's theme state is handled via a small React Context instead, since it has exactly one consumer; see `Router/ApplicationRouter.tsx`'s own comment on that choice).

---

## 10. Operational Invariants

### 1. Pure Data Grounding (Zero Fake / Mock Arrays in Production Code Paths)
- Rendered content must come from active backend API responses once the backend is wired up.
- Any mock implementation standing in for a not-yet-wired backend call must be clearly marked as such in the Service file itself (see `KnowledgeBaseQueryService.ts`'s own provenance comment) — never silently indistinguishable from a real implementation.

---

## 11. Code Quality & Pre-Generation Checklist

Before delivering or modifying any client code, verify that:

- [ ] Component is a functional component with explicit `React.JSX.Element` return type.
- [ ] Component is `export default` with a matching file name and architectural suffix.
- [ ] Props are defined in an exported interface `[ComponentName]Props`.
- [ ] Zero `any` types are used.
- [ ] All constants, routes, and storage keys are referenced from a `*CON.ts` class in `ALL_CAPS`.
- [ ] All service or utility functions are encapsulated in classes with `public static current`.
- [ ] Server data is queried and mutated through `TanstackQueryClientService.current`.
- [ ] `tsc -b` and the Vite build complete with **0 errors**.
