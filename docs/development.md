---
description: Project layout, code quality tools, dependency management and how to work on this documentation.
---

# Development

## Project layout

Files marked ✓ exist. The rest is the planned layout.

```text
learn-rag/
├── README.md                ✓
├── pyproject.toml           ✓  dependencies and tool settings
├── uv.lock                  ✓  exact dependency versions
├── Dockerfile               ✓  application image
├── docker-compose.yml       ✓  Qdrant, Phoenix, the application, docs preview
├── mkdocs.yml               ✓  documentation site settings
├── .env.example             ✓
├── .github/workflows/
│   └── docs.yml             ✓  builds and publishes this site
├── docs/                    ✓  the pages of this site
├── data/
│   ├── raw/                 ✓  source documents (git-ignored)
│   └── eval/                ✓  golden question sets
├── src/rag/
│   ├── config.py            ✓  typed settings
│   ├── cli.py               ✓  Typer commands
│   ├── models.py               Document, Chunk, SearchResult, Answer
│   ├── ingest/                 loaders, chunking, ingestion pipeline
│   ├── embed/                  sentence-transformers wrapper
│   ├── store/                  Qdrant collection, upsert, search
│   ├── retrieve/               dense, sparse, fusion, rerank, query
│   ├── generate/               provider interface, Claude, Ollama, prompts
│   ├── eval/                   metrics and runner
│   ├── tracing.py              OpenTelemetry setup
│   └── api.py                  FastAPI app
├── tests/                   ✓
└── notebooks/                  experiments and write-ups
```

## Tooling

Code quality tools run on your machine and need [uv](https://docs.astral.sh/uv/).

```bash
brew install uv
uv sync
```

`uv sync` creates `.venv` with every dependency. uv installs Python 3.12 itself, so the system Python is not used.

| Task | Command |
| --- | --- |
| Lint | `uv run ruff check .` |
| Format | `uv run ruff format .` |
| Type check | `uv run mypy src` |
| Test | `uv run pytest` |
| Run the CLI on the host | `uv run rag check` |

Run all four checks before committing:

```bash
uv run ruff check . && uv run ruff format --check . && uv run mypy src && uv run pytest
```

## Dependencies

Dependencies are declared in `pyproject.toml` and pinned exactly in `uv.lock`.

```bash
uv add qdrant-client           # add a runtime dependency
uv add --group dev pytest-cov  # add a development dependency
uv lock                        # refresh the lockfile after a manual edit
```

Commit `pyproject.toml` and `uv.lock` together. The Docker build uses `uv sync --locked` and fails if the two disagree, which keeps every image reproducible.

After changing dependencies, rebuild the image:

```bash
docker compose build rag
```

## Tests

- Unit tests live in `tests/` and need no services.
- Tests that need Qdrant will be marked `integration` and skipped when it is not running.
- From Phase 6, the evaluation run doubles as a regression check: a change that lowers the metrics is caught before it is merged.

## Conventions

- **One stage, one module.** Each pipeline stage is a plain function or small class with typed inputs and outputs.
- **One change at a time.** Measure with `rag eval` before and after.
- **Settings go through `config.py`.** Code never reads environment variables directly.
- **No secrets in git.** Keys belong in `.env`.

## Working on this documentation

The site is built with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/). Pages are Markdown files in `docs/`, and the navigation is defined in `mkdocs.yml`.

### Preview locally

=== "Docker"

    ```bash
    docker compose --profile docs up docs
    ```

=== "Host, with uv"

    ```bash
    uv run --only-group docs mkdocs serve -a localhost:8001
    ```

Open <http://localhost:8001>. The page reloads when you save a file.

### Check before pushing

```bash
uv run --only-group docs mkdocs build --strict
```

`--strict` turns warnings, such as a broken link between pages, into errors. The publishing workflow uses the same flag.

### Publishing

Every push to `main` that touches the documentation runs `.github/workflows/docs.yml`, which builds the site and deploys it to GitHub Pages. Pull requests build the site without deploying, so broken links are caught in review.

One-time setup in the repository on GitHub: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

### Writing pages

| To add | Write |
| --- | --- |
| A callout | `!!! note "Title"` followed by indented text |
| A collapsible callout | `??? tip "Title"` |
| Tabs | `=== "Tab name"` followed by indented content |
| A diagram | A fenced code block with the language `mermaid` |
| A new page | A Markdown file in `docs/`, plus an entry under `nav` in `mkdocs.yml` |
