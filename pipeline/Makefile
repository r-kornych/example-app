.PHONY: install test lint

install:
	uv sync

test:
	systemd-run --user --scope -p MemoryMax=6G -p MemorySwapMax=0 timeout 600 uv run pytest

lint:
	uv run ruff check src tests
