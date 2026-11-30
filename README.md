# OCR Platform skeleton

A skeleton proposal, not a finished product: it shows the code structure and its rules.

- `backend/`: Platform API, a layered modular monolith on FastAPI.
- `pipeline/`: OCR Pipeline Service. It shares no code with the API.

# Backend

Paths and commands in this section are relative to `backend/`.

FastAPI backend built as a **modular monolith**. It is one deployable application with one PostgreSQL database, split into independent domain modules. Each module can be developed, tested, replaced or removed without touching the others.

## Architecture

```
app/
├── core/                 # shared infrastructure, knows nothing about modules
├── modules/              # one package per business domain
│   ├── projects/
│   ├── profiles/
│   ├── pricing/
│   └── ...
├── modules_registry.py   # the list of enabled modules
└── main.py               # builds the FastAPI app from the registry
```

### Module layout

Every module has the same structure:

```
<module>/
├── __init__.py      # Module(name, router, depends_on)
├── routers/
│   ├── api.py       # all URLs and tags of the module, nothing else
│   └── routes/      # endpoint files, one per resource
├── services/        # business logic; the public API of the module
├── repositories/    # database access, subclasses of SQLAlchemyRepository
├── models/          # SQLAlchemy models, tables named '<module>__<table>'
├── schemas/         # Pydantic request/response schemas; public API of the module
├── filters/         # fastapi-filter classes for list endpoints
├── migrations/      # Alembic migrations of this module only
├── tests/           # tests of this module
├── utils/           # pure helpers without DB or HTTP access
├── constants.py
└── exceptions.py
```

Inside a module the layers depend top-down: `routers → services → repositories → models`.

### Rules between modules

- A module may import another module only through its `services` and `schemas`, and only if that module is listed in its `depends_on`.
- A foreign key may point only to tables of the same module or of a module in `depends_on`.
- A foreign key to another module's table uses `ondelete="RESTRICT"`, never `CASCADE` or `SET NULL`: data is removed child-to-parent explicitly, as the architecture's retention rule requires. Inside a module cascades are allowed.
- No ORM `relationship()` to another module's model: keep the id and load the object through that module's service.
- A many-to-many table lives in the dependent module (e.g. `projects__member` in `projects` if `projects` depends on `users`).
- Dependencies must not form cycles.
- `core` never imports from `modules`.

`tests/test_architecture.py` checks these rules, except the one about `relationship()`.

### Core

`app/core` holds only what every module needs: the database session (`DbSession`), the base `SQLAlchemyRepository`, models mixins, business exceptions, settings and logging. Lists use `fastapi-pagination` (`Page`) and `fastapi-filter`.

### Settings (proposal)

Settings use `pydantic-settings` and are built at process start through cached `get_*_settings()` functions, never at import time.

- **Shared settings** live in `app/core/settings.py` and hold only what the whole application needs: `DATABASE_URL`, `DEBUG`, `API_PREFIX`, `CORS_ALLOWED_ORIGINS`, and later auth (Cognito).
- **Module settings** live in `app/modules/<module>/settings.py`, only in modules that actually need their own parameters. Each module uses its own env prefix, so names never clash and removing a module removes its settings with it.

```python
# app/modules/review/settings.py
from datetime import timedelta
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class ReviewSettings(BaseSettings):
    CLAIM_EXPIRY: timedelta = timedelta(minutes=15)

    model_config = SettingsConfigDict(env_prefix="REVIEW_", env_file=(".env", ".env.local"), extra="ignore")


@lru_cache
def get_review_settings() -> ReviewSettings:
    return ReviewSettings()
```

```dotenv
REVIEW_CLAIM_EXPIRY=PT20M
ROLLS_RUN_QUEUE_URL=https://sqs.<region>.amazonaws.com/<account>/run-queue
STUDIO_BENCH_QUEUE_URL=https://sqs.<region>.amazonaws.com/<account>/bench-queue
```

Rules:

- `core` never holds module-specific fields; a module never reads another module's settings (only `services` and `schemas` are public).
- A module without its own parameters has no `settings.py`.
- Per-project and per-profile configuration (sample budget, thresholds, prompts) is data in the database, not environment settings.

### Routing

Every URL of a module is declared in one file, `routers/api.py`, so the real paths are visible in one place:

```python
# app/modules/pricing/routers/api.py
from fastapi import APIRouter

from app.modules.pricing.routers.routes import estimates, human_rates, llm_prices

router = APIRouter()

router.include_router(llm_prices.router, prefix="/pricing/llm-prices", tags=["Pricing"])
router.include_router(human_rates.router, prefix="/pricing/human-rates", tags=["Pricing"])
router.include_router(estimates.router, prefix="/pricing/estimates", tags=["Pricing"])
```

```python
# app/modules/pricing/routers/routes/llm_prices.py
router = APIRouter()


@router.get("")                  # GET /api/v1/pricing/llm-prices
@router.get("/{price_id}")       # GET /api/v1/pricing/llm-prices/{price_id}
```

Rules:

- Endpoint files live in `routers/routes/<resource>.py`, create a bare `APIRouter()` and declare paths relative to their resource: `""` for the collection, `"/{id}"` for one item.
- Only `routers/api.py` calls `include_router`, always with the full `prefix` (starting with the module's URL root) and `tags`. `routers/__init__.py` and `routers/routes/__init__.py` stay empty; no endpoint files directly in `routers/`.
- `Module.router` is the router from `routers/api.py`; `main.py` adds only the global `API_PREFIX` (`/api/v1`).
- Trailing slashes are not redirected (`redirect_slashes=False`): `/api/v1/projects` works, `/api/v1/projects/` returns 404. No hidden 307 redirects that drop the request body or auth headers behind the load balancer.
- Worker-only endpoints live under `/internal/...` (the `processing` module).

`tests/test_architecture.py` checks that every module has `routers/api.py` and `routers/routes/`, that no endpoint file sits next to `api.py`, that no other file sets `prefix`/`tags` or includes routers, and that no endpoint is declared twice.

## Getting started

```bash
cd backend
make install    # uv sync
make db-up      # local PostgreSQL in Docker
make migrate    # apply migrations of all modules
make run        # http://localhost:8010/docs
```

## Migrations

Each module owns its own Alembic branch in `app/modules/<module>/migrations`, so several developers can add migrations in parallel without merge heads.

```bash
make migration module=pricing m="add discount"   # new migration in the pricing branch
make migration-init module=rolls                  # first migration of a new module
make migrate                                      # alembic upgrade heads
make downgrade module=pricing                     # roll back one step of pricing only
```

- Autogenerate with `module=` only sees the tables of that module.
- A migration that adds a foreign key to another module's table needs `depends_on` on that table's revision. `alembic/env.py` fills it in automatically on autogenerate (`make migration` / `make migration-init`); check it when writing a migration by hand.
- List only the nearest revision in `depends_on`: if `rolls` needs `profiles` and `profiles` already depends on `projects`, write only the `profiles` revision. Redundant entries break `upgrade heads` after a downgrade.
- Never edit a migration that has reached the shared dev or prod database; add a new one.

## Adding a module

Copy the closest existing module (`projects` is the reference CRUD module) and rename it:

1. Create `app/modules/<name>/` in the standard layout above; tables are named `<name>__<table>`.
2. Declare `module = Module(name=..., router=..., depends_on=(...))` in `__init__.py`.
3. Add the module to `app/modules_registry.py` and its `migrations` folder to `version_locations` in `alembic.ini`.
4. `make migration-init module=<name>`: `depends_on` is filled in automatically with the nearest revisions of the modules the new foreign keys point to.
5. `make migrate && make test`; `tests/test_architecture.py` reports any broken rule.

## Removing a module

1. Make sure no other module lists it in `depends_on`.
2. Drop its tables: `uv run alembic downgrade <name>@base`.
3. Delete its folder, its line in `modules_registry.py` and its line in `alembic.ini`.

## Tests

```bash
make test                          # all tests
uv run pytest app/modules/pricing  # tests of one module
```

`tests/` holds application-wide tests (architecture, app assembly); module tests live in `app/modules/<module>/tests`.

# Pipeline

Paths and commands in this section are relative to `pipeline/`.

```
src/ocr_pipeline/
├── contracts/     # public contract; strategies may import only from here
├── runner/        # stages: intake, preprocess, read, key, deliver
├── strategies/    # plug-ins registered under the 'ocr.strategies' entry point
├── registry/      # resolves the pinned strategy version
├── llm_gateway/   # provider abstraction; only a fake provider for now
├── adapters/      # storage, queue and Processing API clients
└── launchers/     # batch, bench and local entry points
```

Workers write results through the API's internal Processing endpoint and never touch its database.

```bash
cd pipeline
make install
make test
```
