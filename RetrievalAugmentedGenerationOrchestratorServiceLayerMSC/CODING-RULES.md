# Coding Rules (Orchestrator — FastAPI / Python)

> **Provenance**: Ported from the original C# `CODING-RULES.md` for this project's Orchestrator, which is implemented in FastAPI/Python instead of ASP.NET Core. This file keeps the *philosophy* of the original (strict typing, feature-based layering, Singleton/Assertion/Validator patterns, `APIResponse` envelope, `/Api/V1` routing) and translates every C#-specific mechanism into its FastAPI/SQLAlchemy/Pydantic equivalent. These rules apply **only** to `RetrievalAugmentedGenerationOrchestratorServiceLayerMSC`. The Tauri/React Client is governed separately (and is out of scope until its own coding rules are written).

---

## 1. General Principles

- Code must be clean, modular, strongly typed, and organized by feature.
- Use aggressive code splitting. Separate responsibilities into distinct classes/files whenever possible.
- Do not allow unrelated responsibilities to accumulate in a single class.
- Prefer reusable abstractions over duplicated implementations.
- **Everything is a class.** There are no loose/free-floating functions and no loose module-level constants. A function that isn't a method belongs on a class — a `Utility`, a `Helper`, or whichever architectural category fits.
- Use the Singleton pattern whenever it is safe and appropriate (see §6, §8).
- Singleton objects must be safe for application-wide use and must not contain request-specific or mutable per-user state.
- Use FastAPI's dependency-injection system (`Depends(...)`) for dependency management even when the underlying implementation is a Singleton provider.
- Do not introduce unnecessary architectural complexity merely for the sake of abstraction.

### Strong Typing

- Everything must be strongly and explicitly typed using Python type hints.
- Avoid `Any` and untyped containers unless technically unavoidable (and comment why when you do).
- Avoid implicit `Optional` — always write `X | None` explicitly rather than relying on a default of `None` to imply it.
- Collections must use explicit generic types (`list[DocumentDTO]`, not `list`).
- Code must pass strict static type checking (mypy/pyright strict mode) and Ruff linting without suppressions, except where a suppression is justified by a third-party library limitation.
- Use Pydantic v2 models for every request/response/DTO boundary — never hand-rolled `dict`s as contracts.

Example:

```python
name: str = "Jett"
age: int = 25
height: float = 6.1
is_active: bool = True
population: int = 1_000_000
```

---

## 2. Naming Conventions

All file names, folder names, class names, and enum names must use **PascalCase**. Constants use **SCREAMING_SNAKE_CASE**. This explicitly deviates from standard PEP 8 (which prefers `snake_case` modules) — that deviation is intentional for this project and must be followed consistently.

### Type-specific suffixes

Types/classes must use a suffix corresponding to their architectural/type category.

Examples:

```text
AuthenticationController
AuthenticationService
AuthenticationAssertion

UserClass
UserInterface
UserDTO
UserRecord
UserType
UserCON
UserUtility
UserHelper
UserValidator
UserException
```

Use the appropriate suffix rather than arbitrarily naming a type `Class`.

### Abbreviations

Prefer complete, fully-spelled words over abbreviations in class, file, and member names (e.g. `Database`, not `DB` in identifiers — the SQLAlchemy session dependency is `GetDatabaseSessionAsynchronous`, never `GetDbSession`).

This rule governs code identifiers, file names, and folder names only. It does not apply to user-facing text (UI labels, document metadata, displayed field names).

The only recognized abbreviations are the following explicitly-approved application-wide terms, which must always be written in full capitals rather than a single leading capital:

- `EN` — Environment (e.g. `ENValidatorHelper`, `ENKeyNotFoundException`)
- `IP` — Internet Protocol
- `DNS` — Domain Name System
- `URL` — Uniform Resource Locator
- `SMTP` — Simple Mail Transfer Protocol
- `OS` — Operating System
- `VM` — Virtual Machine
- `DBA` — Database Administrator
- `SLA` — Service Level Agreement
- `CPU` — Central Processing Unit
- `RAM` — Random Access Memory
- `GB` — Gigabyte
- `RAG` — Retrieval Augmented Generation (the technique this project implements)
- `RK` — RetreviaKentro, this project's product name; also the database table-name prefix, see §19
- `LLM` — Large Language Model
- `OCR` — Optical Character Recognition

Do not introduce a new abbreviation without first adding it to this list.

### Standard Naming

```text
Classes          PascalCase + appropriate type suffix
Interfaces       PascalCase + Interface   (typing.Protocol or abc.ABC)
DTOs             PascalCase + DTO         (Pydantic v2 models)
Records          PascalCase + Record      (frozen dataclass or immutable Pydantic model)
Types            PascalCase + Type        (type aliases / enums)
Constants        PascalCase class name holding SCREAMING_SNAKE_CASE members, suffix CON
Utilities        PascalCase + Utility
Helpers          PascalCase + Helper
Validators       PascalCase + Validator
Exceptions       PascalCase + Exception
Middleware       PascalCase + Middleware
Controllers      PascalCase + Controller
Services         PascalCase + Service
Assertions       PascalCase + Assertion
```

### Methods

Methods use PascalCase.

Asynchronous methods must use the full `Asynchronous` suffix — Python's `async def` keyword is not considered sufficient signal on its own under this project's convention.

```python
def GetUser(self) -> UserDTO: ...
def CreateAsset(self) -> AssetDTO: ...

async def GetUserAsynchronous(self) -> UserDTO: ...
async def CreateAssetAsynchronous(self) -> AssetDTO: ...
async def ValidateRequestAsynchronous(self) -> bool: ...
```

Do not use the abbreviated `Async` suffix.

### Fields, Parameters, and Constants

```text
Private fields       _camelCase
Parameters            camelCase
Local variables       camelCase
Public attributes     PascalCase
Constants (module members inside a *CON class)   SCREAMING_SNAKE_CASE
```

Pydantic DTOs must declare an alias generator so the Python-side attribute can stay PascalCase while still satisfying §15 (JSON Property Naming):

```python
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_pascal

class ApplicationBaseDTO(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_pascal,
        populate_by_name=True,
    )
```

Every DTO in the project inherits from `ApplicationBaseDTO` rather than redeclaring this configuration.

---

## 3. Feature Architecture

A feature represents a distinct business/application capability.

Examples:

```text
DocumentIngestion
KnowledgeBaseQuery
Retrieval
ModelOrchestration
```

Technical infrastructure such as logging, middleware, database infrastructure, or configuration is not automatically considered a feature.

Each feature must follow the standardized structure:

```text
Features/
└── ${FeatureName}/
    ├── ${FeatureName}Controller.py
    ├── Services/
    │   └── ${FeatureName}Service.py
    ├── Assertion/
    │   └── ${FeatureName}Assertion.py
    ├── Constants/
    ├── Models/
    └── Utilities/
```

---

## 4. Feature Models

All enums, DTOs, records, and other data-representation types belonging specifically to a feature must be stored under:

```text
Features/${FeatureName}/Models/
```

Behavioral classes such as controllers, services, assertions, validators, middleware, helpers, and utilities must remain in their designated architectural folders even though they are technically classes.

All model filenames must follow the applicable naming convention.

---

## 5. Global Components

A component may be moved to a global location when it is used across multiple features or is explicitly intended to be application-wide.

Global structure:

```text
Service/
    *Service.py

Constants/
    *CON.py

Models/
    Interfaces/
        *Interface.py

    Types/
        *Type.py

    DTOs/
        *DTO.py

    Classes/
        *Class.py

    Records/
        *Record.py

Utilities/
    *Utility.py

Middlewares/
    *Middleware.py

Helpers/
    *Helper.py

Exceptions/
    *Exception.py

Validators/
    *Validator.py
```

Do not move feature-specific code into global folders merely because it might theoretically be reusable.

---

## 6. Singleton Rules

- Prefer Singleton when an object is stateless and safe for application-wide use.
- Singleton objects must not contain request-specific state, user-specific state, or mutable shared state unless explicitly designed for thread-/async-safe concurrent access.
- Register Singletons as FastAPI dependencies via a provider function wired to `Depends(...)`, so consuming code never instantiates them directly.
- Controllers must not be manually implemented as Singleton objects.
- The SQLAlchemy `AsyncSession` must **never** be Singleton — one session per request, provided through a FastAPI dependency.
- Request-specific state must never be stored in Singleton instances.
- Do not use Singleton merely to avoid proper dependency injection.

---

## 7. Dependency Injection

- Dependencies must be injected via FastAPI's `Depends(...)` rather than manually instantiated inside a controller or service.
- Controllers must receive their dependencies through constructor injection (the controller class's `__init__`), with FastAPI route functions acting as thin bound-method wrappers (see §11).
- Controllers must not instantiate services using a bare constructor call inside a route method.
- Services must not manually instantiate other application services when those services can be injected.
- Use a Singleton provider when the component is stateless and safe for application-wide use (see §8).
- Use a per-request provider when Singleton would create incorrect state or concurrency behavior (e.g. the database session).

---

## 8. Global Helpers

All global helper classes must follow the Singleton pattern.

Example:

```python
class ExampleHelper:
    _current: "ExampleHelper | None" = None

    def __init__(self) -> None:
        if ExampleHelper._current is not None:
            raise RuntimeError("ExampleHelper is a Singleton; use ExampleHelper.Current().")

    @classmethod
    def Current(cls) -> "ExampleHelper":
        if cls._current is None:
            cls._current = cls.__new__(cls)
        return cls._current
```

Helpers must remain stateless unless thread-/async-safe shared state is explicitly required.

---

## 9. Validators

Validators belong under:

```text
Validators/
```

or the appropriate feature-specific validation location when applicable.

Validators must:

- Follow the Singleton pattern.
- Expose a single public `Validate(...)` method returning `bool`.
- Perform only one type of validation.
- Return `True` when validation succeeds.
- Return `False` when validation fails.
- Not perform unrelated business logic.
- Not access request-specific mutable state.

Custom validators use:

```text
*Validator.py
```

Private implementation details may be introduced when necessary, but the public validation contract must remain a single `Validate(...)` method.

---

## 10. Assertion Pattern

Every feature requiring request validation must have:

```text
Features/${FeatureName}/Assertion/${FeatureName}Assertion.py
```

The assertion class must use the Singleton pattern.

Example:

```python
class DocumentIngestionAssertion:
    _current: "DocumentIngestionAssertion | None" = None

    @classmethod
    def Current(cls) -> "DocumentIngestionAssertion":
        if cls._current is None:
            cls._current = cls()
        return cls._current

    def AssertUploadRequest(self, request: "DocumentUploadRequestDTO | None") -> None:
        if request is None:
            raise ValidationException("Document upload request body cannot be empty.")

        if not request.FileName or not request.FileName.strip():
            raise ValidationException(["A file name must be provided."])
```

Controllers should call the feature-specific assertion method rather than duplicating the same validation.

Correct:

```python
DocumentIngestionAssertion.Current().AssertUploadRequest(request)
```

Do not perform duplicate null/empty checks in the controller when the assertion already performs them.

---

## 11. Controllers

FastAPI's idiomatic style is function-based path operations; this project overrides that with class-based controllers to satisfy §1's "everything is a class" rule. A controller is a class that owns an `APIRouter` and registers its own bound methods as route handlers inside `__init__`.

Controllers must:

- Use the appropriate feature service (injected, not instantiated).
- Validate requests through the feature Assertion class.
- Return structured `APIResponse[T]` responses.
- Use `try/except` blocks for endpoint handling.
- Never contain business logic that belongs in services.
- Never directly access database infrastructure unless explicitly required by the architecture.
- Never expose persistence entities (SQLAlchemy models) directly as API contracts.

Example:

```python
from fastapi import APIRouter, Depends

class DocumentIngestionController:
    def __init__(self, documentIngestionService: DocumentIngestionService = Depends()) -> None:
        self._documentIngestionService = documentIngestionService
        self.Router = APIRouter()
        self.Router.add_api_route(
            ApplicationRouteFactory.DocumentIngestionRoutes.UPLOAD_DOCUMENT,
            self.UploadDocumentAsynchronous,
            methods=["POST"],
        )

    async def UploadDocumentAsynchronous(
        self,
        request: DocumentUploadRequestDTO | None = None,
    ) -> APIResponse[DocumentUploadResponseDTO]:
        try:
            DocumentIngestionAssertion.Current().AssertUploadRequest(request)

            response = await self._documentIngestionService.UploadDocumentAsynchronous(request)

            return APIResponse[DocumentUploadResponseDTO].Succeeded(
                response,
                "Document uploaded successfully.",
                200,
            )
        except ValidationException as validationException:
            return APIResponse[DocumentUploadResponseDTO].Failed(
                validationException.Message,
                validationException.ValidationErrors,
                400,
            )
        except Exception:
            return APIResponse[DocumentUploadResponseDTO].Failed(
                "An unexpected error occurred while processing the upload request.",
                [],
                500,
            )
```

---

## 12. API Response Rules

The response wrapper must always be named:

```text
APIResponse
```

Never use:

```text
ApiResponse
ApiResponseClass
APIResponseClass
```

Generic API responses must use Python's `Generic[T]`:

```python
from typing import Generic, TypeVar
from pydantic import ConfigDict
from pydantic.alias_generators import to_pascal

ResponseDataType = TypeVar("ResponseDataType")

class APIResponse(BaseModel, Generic[ResponseDataType]):
    model_config = ConfigDict(alias_generator=to_pascal, populate_by_name=True)

    Status: bool
    Message: str
    Data: ResponseDataType | None = None
    Errors: list[str] = []

    @classmethod
    def Succeeded(cls, data: ResponseDataType, message: str, statusCode: int) -> "APIResponse[ResponseDataType]":
        return cls(Status=True, Message=message, Data=data, Errors=[])

    @classmethod
    def Failed(cls, message: str, errors: list[str], statusCode: int) -> "APIResponse[ResponseDataType]":
        return cls(Status=False, Message=message, Data=None, Errors=errors)
```

All standard API endpoints must return `APIResponse[T]`.

Exceptions may apply to protocol-specific responses such as file downloads or `204 No Content` responses where an envelope is technically inappropriate.

API responses must:

- Have consistent success/error structures.
- Use the correct HTTP status code.
- Never expose internal implementation details.
- Never expose stack traces.
- Never expose raw database errors.
- Never expose connection strings or filesystem paths.
- Never expose secrets (including Ollama endpoint internals beyond what's needed, or model weights/paths).

---

## 13. API Endpoint Rules

Every API endpoint must begin with the exact prefix:

```text
/Api/V1
```

Endpoint paths must:

- Use PascalCase.
- Use complete names.
- Never use abbreviations.
- Never use lowercase, camelCase, kebab-case, or snake_case route segments.

Correct:

```text
/Api/V1/DocumentIngestion/UploadDocument
/Api/V1/KnowledgeBaseQuery/AskQuestion
/Api/V1/Retrieval/SearchDocuments
```

Incorrect:

```text
/api/v1/document-ingestion/upload-document
/Api/V1/DocIngest/Upload
```

unless the abbreviation is an explicitly defined application-wide term (§2).

---

## 14. Route Factory

Route strings must never be hardcoded directly in controllers.

All controller and action routes must reference:

```text
Factories/ApplicationRouteFactory.py
```

Example:

```python
class ApplicationRouteFactory:
    class DocumentIngestionRoutes:
        CONTROLLER_URL = "/Api/V1/DocumentIngestion"
        UPLOAD_DOCUMENT = "/Api/V1/DocumentIngestion/UploadDocument"

    class KnowledgeBaseQueryRoutes:
        CONTROLLER_URL = "/Api/V1/KnowledgeBaseQuery"
        ASK_QUESTION = "/Api/V1/KnowledgeBaseQuery/AskQuestion"
```

Note constant identifiers are SCREAMING_SNAKE_CASE (§2), while the route **string values** they hold remain PascalCase text, preserving `/Api/V1` and complete names.

Do not duplicate route literals between controllers.

---

## 15. JSON Property Naming

All API JSON property names must use PascalCase.

Correct:

```json
{
    "Status": true,
    "Message": "Hello, world"
}
```

Incorrect:

```json
{
    "status": true,
    "message": "Hello, world"
}
```

Every Pydantic DTO must inherit `ApplicationBaseDTO` (§2) so `model_dump(by_alias=True)` / FastAPI's response serialization emits PascalCase keys. The application-wide FastAPI response model configuration must default to `by_alias=True`. Do not introduce per-endpoint serialization naming overrides.

---

## 16. Exception Handling

Controllers must handle known application exceptions explicitly; unhandled exceptions are caught by a global FastAPI exception handler (`Middlewares/ExceptionHandlingMiddleware.py`).

At minimum, exception-to-status-code mappings must be defined consistently:

```text
ValidationException        → 400
UnauthorizedException      → 401
ForbiddenException         → 403
NotFoundException          → 404
ConflictException          → 409
Unhandled exception        → 500
```

Unknown exceptions must return a generic error message.

Never return a raw caught exception's message text as the unexpected-error response. Exception details belong in logs (via structlog), not API responses.

---

## 17. Logging

Use `structlog` for structured logging everywhere.

Preferred:

```python
self._logger.warning("Authentication failed for user", userId=userId)
```

Avoid:

```python
self._logger.warning(f"Authentication failed for {userId}")
```

Never log:

- Passwords
- Authentication tokens / API keys
- Database connection strings
- Authorization headers
- Secrets
- Full raw document contents (log a document identifier/hash, not its body)

---

## 18. DTO and Entity Separation

- Controllers must accept Pydantic DTOs for API requests.
- Controllers must return Pydantic DTOs for API responses.
- SQLAlchemy ORM entities must never be returned directly through API endpoints.
- Entity-to-DTO and DTO-to-entity mapping must occur in the Service layer, not the Controller.
- Business/domain models must remain separate from external API contracts where applicable.

---

## 19. Database Rules

- Database operations must use SQLAlchemy 2.0's async engine/session with the `psycopg` (v3) async driver.
- Do not instantiate `AsyncSession` manually when it can be provided through a FastAPI dependency.
- `AsyncSession` must never be Singleton (§6) — one per request.
- User-controlled database input must be parameterized; always use SQLAlchemy's query construction, never raw string-interpolated SQL.
- Do not expose database implementation details (table names, raw constraint errors) through API responses.
- Every table must be explicitly named via `__tablename__` using the template `RK_{Name}TBL`, where `{Name}` is the PascalCase, fully-spelled entity name (e.g. `RK_DocumentsTBL`, `RK_ChunksTBL`, `RK_ConversationsTBL`, `RK_MessagesTBL`). `RK` stands for **RetreviaKentro**, this project's product name. Never rely on SQLAlchemy's default class-name table naming.
- Schema changes go through Alembic migrations — never hand-edit the database schema out of band.
- Vector columns (pgvector) are defined via SQLAlchemy's `Vector` type from the `pgvector.sqlalchemy` integration, dimensioned to match the active embedding model's output (see `RetrievalAugmentedGenerationCodebaseArchitecture/ARCHITECTURE.md` for the current model's dimensionality).
- The target database is named `RetreviaKentroApplicationDatabase`.

---

## 20. Asynchronous Programming

- I/O-bound operations (database, Ollama calls, file I/O, OCR subprocess calls) must use asynchronous APIs when available.
- Asynchronous methods must use the full `Asynchronous` suffix (§2).
- Do not block the event loop with synchronous calls inside an `async def` (e.g. a sync HTTP client, blocking file reads) — use the async-native equivalent or `asyncio.to_thread(...)` when no async-native option exists.
- Do not use `asyncio.to_thread(...)` as a substitute for a readily-available async driver.
- Propagate cancellation/timeouts where the underlying client supports it (e.g. HTTPX timeouts for Ollama calls, statement timeouts for long-running queries).

```python
async def GetDocumentAsynchronous(self) -> DocumentDTO: ...
async def CreateIngestionJobAsynchronous(self) -> IngestionJobDTO: ...
```

---

## 21. Security

- Never hardcode credentials, passwords, API keys, tokens, or connection strings — all such values come from `pydantic-settings`, sourced from environment variables / `.env` files, never committed to git.
- Never log secrets.
- Never return secrets to API clients.
- Never return raw exception details to clients.
- Never disable TLS/certificate validation merely to make an integration work.
- Validate external input (including uploaded file content and metadata) before processing it.
- Database queries involving external input must be parameterized.
- This stage of the project has **no authentication** by explicit decision — do not add auth scaffolding (JWT, sessions, API keys) until that decision is revisited.

---

## 22. AI Agent Repository Rules

Before creating or modifying code, the AI agent must inspect the existing repository.

The agent should:

1. Inspect the relevant feature directory.
2. Search for existing implementations.
3. Search for existing services, models, utilities, validators, assertions, exceptions, and constants.
4. Inspect related `Interface`/`Protocol` contracts.
5. Inspect FastAPI dependency wiring (`Depends(...)` providers).
6. Inspect existing route definitions in `ApplicationRouteFactory`.
7. Reuse existing functionality whenever applicable.
8. Make the smallest change necessary to fulfill the task.
9. Run Ruff, the type checker, and pytest for the affected code when possible.

The agent must not blindly create a new implementation when an equivalent implementation already exists.

---

## 23. No-Hallucination Rules

The AI agent must never invent:

- Classes, methods, properties
- Database tables / columns
- API endpoints / contracts
- PyPI packages
- Framework APIs
- Configuration values / environment variables
- **Ollama model names** (only use models confirmed installed/configured — see `ARCHITECTURE.md`'s model-tier table)
- Versions, file paths, module paths
- Existing functionality or infrastructure resources

If required information cannot be determined from the repository, task, or available documentation:

- Do not guess.
- Ask for clarification when necessary.
- Otherwise explicitly identify the missing information.

A plausible assumption must never be presented as an established project fact.

---

## 24. Existing Code Is the Source of Truth

- Treat the existing repository architecture and implementation as the primary source of truth.
- Before creating a new abstraction, search for an existing equivalent.
- Preserve existing behavior unless the task explicitly requires behavior changes.
- Do not rewrite functioning code merely to make it conform to personal preferences.
- Do not change public contracts unless explicitly requested.

---

## 25. Dependencies

- Do not introduce a new dependency (via `uv add`) without explicit approval.
- Prefer existing project dependencies when they can satisfy the requirement.
- Do not upgrade package versions unless explicitly requested or required and approved.
- Do not add external services or infrastructure dependencies (this project runs fully on-prem/local — no external SaaS APIs) without explicit approval.

---

## 26. Minimal-Change Rule

Until explicitly instructed otherwise:

- Change only the code required to complete the requested task.
- Do not refactor unrelated code, rename unrelated files, or reformat unrelated files.
- Do not perform opportunistic cleanup.

If a required change exposes an architectural problem outside the task, report it rather than silently expanding the scope.

---

## 27. File Modification Rules

The agent must not rename, move, or delete existing files unless:

1. The task explicitly requests it, or
2. The change is strictly necessary to implement the requested functionality.

When moving or renaming a file is necessary, all affected imports/references must be updated and the project must be verified.

---

## 28. Testing

- New business logic should have corresponding `pytest` tests; API-level tests use `HTTPX`'s async client against the FastAPI app.
- Tests must follow the existing project testing architecture — do not invent a new testing framework.
- Tests must verify behavior rather than merely increasing code coverage.
- Existing tests must not be removed merely because they fail after a change; update them consistently with the new requirement instead.

---

## 29. Build and Verification

After modifying code, the agent must run Ruff, the type checker, and the relevant pytest suite when the environment allows it.

The agent must never claim:

```text
"Tests passed."
"Everything works."
"Implementation verified."
```

unless the corresponding verification was actually performed. If verification cannot be performed, explicitly state so and give the reason.

---

## 30. Rule Precedence

When rules conflict, use the following priority:

1. Explicit task requirements
2. Security and correctness
3. Existing project architecture and public contracts
4. Feature-specific rules
5. Global coding rules
6. Formatting and stylistic preferences

---

## 31. Agent Assumption Policy

The agent may make only trivial assumptions that do not affect architecture, behavior, security, API contracts, data integrity, or dependencies. For any assumption that could materially affect implementation: ask for clarification, or explicitly identify the assumption before proceeding when the task permits it. Never silently make material architectural or behavioral assumptions.

---

## 32. Scope Discipline

The agent must remain within the scope of the requested task. Do not add unrelated features, refactor unrelated architecture, upgrade dependencies, change API contracts, change database schemas, or introduce new infrastructure unless explicitly required or approved. This explicitly includes **not** building Kafka or Redis/ARQ integration until that phase is explicitly greenlit (see `ARCHITECTURE.md`), and **not** modifying the Tauri Client service under any circumstance unless a task is explicitly scoped there.
