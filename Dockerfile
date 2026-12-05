# syntax=docker/dockerfile:1

# ---- Build stage: resolve and install dependencies with uv -------------------
FROM python:3.12-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

# Compile bytecode for faster start-up, copy files instead of hard-linking
# (the cache is a separate mount), and use the image's Python, not a download.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Install dependencies first, without the project itself. This layer is reused
# until pyproject.toml or uv.lock changes, so code edits rebuild in seconds.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

# Then install the project as a regular (non-editable) package.
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-editable


# ---- Runtime stage: only Python and the virtual environment ------------------
FROM python:3.12-slim-bookworm AS runtime

# Run as an unprivileged user.
RUN groupadd --system --gid 1000 rag \
    && useradd --system --uid 1000 --gid rag --create-home rag

WORKDIR /app

COPY --from=builder --chown=rag:rag /app/.venv /app/.venv

# Hugging Face models (embeddings, reranker) are cached here. The directories
# are created with the right owner so mounted volumes are writable.
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HF_HOME=/home/rag/.cache/huggingface
RUN mkdir -p /app/data "$HF_HOME" && chown -R rag:rag /app/data /home/rag/.cache

USER rag

ENTRYPOINT ["rag"]
CMD ["--help"]
