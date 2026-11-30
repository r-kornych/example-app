.PHONY: install db-up db-down run migration migration-init migrate downgrade test lint

install:
	uv sync

db-up:
	docker compose up -d postgres

db-down:
	docker compose down

run:
	uv run uvicorn app.main:create_app --factory --reload --host 0.0.0.0 --port 8010

# make migration module=pricing m="add discount"
migration:
	uv run alembic -x module=$(module) revision --autogenerate --head=$(module)@head -m "$(m)"

# First migration of a new module; add its folder to version_locations in alembic.ini before running
migration-init:
	uv run alembic -x module=$(module) revision --autogenerate --head=base --branch-label=$(module) --version-path=app/modules/$(module)/migrations -m "$(module) initial"

migrate:
	uv run alembic upgrade heads

# make downgrade module=pricing
downgrade:
	uv run alembic downgrade $(module)@-1

test:
	systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 timeout 600 uv run pytest

lint:
	uv run ruff check app tests
