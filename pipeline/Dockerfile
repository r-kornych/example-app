FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /usr/local/bin/uv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --extra aws --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev --extra aws

ENV PATH="/app/.venv/bin:$PATH"

# One image for every launcher: Batch jobs use the default command, the bench service overrides it.
CMD ["ocr-pipeline-batch"]
