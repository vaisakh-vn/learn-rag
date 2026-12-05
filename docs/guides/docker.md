---
description: How the Docker image is built, what each Compose service does, where data lives and how to fix common problems.
---

# Docker setup

The whole project runs in containers. This page explains what each piece does, so you can change it with confidence.

## Services

`docker-compose.yml` defines four services.

| Service | Image | Purpose | Starts with `up` |
| --- | --- | --- | --- |
| `qdrant` | `qdrant/qdrant` | Vector database | Yes |
| `phoenix` | `arizephoenix/phoenix` | Tracing UI and collector | Yes |
| `rag` | Built from `Dockerfile` | The application | No, run on demand |
| `docs` | `squidfunk/mkdocs-material` | Live preview of this documentation | No, run on demand |

Image versions are pinned in `docker-compose.yml`, so everyone gets the same stack.

### Why `rag` does not start with `up`

The application is a command-line tool for now. It has nothing to keep running. Each command starts a fresh container and removes it when done:

```bash
docker compose run --rm rag check
```

Compose puts the service in a profile named `cli`, which keeps it out of `docker compose up`. When the API is added in Phase 6, it will be a long-running service on port 8000.

## How the image is built

The `Dockerfile` uses two stages.

```mermaid
flowchart LR
    subgraph B[Stage 1: builder]
        B1[python:3.12-slim + uv] --> B2[Install locked<br/>dependencies]
        B2 --> B3[Install the<br/>project]
    end
    subgraph R[Stage 2: runtime]
        R1[python:3.12-slim] --> R2[Copy .venv only]
        R2 --> R3[Run as user rag]
    end
    B3 -->|.venv| R2
```

| Choice | Reason |
| --- | --- |
| Two stages | Build tools stay out of the final image, which keeps it small |
| Dependencies before code | Docker reuses the dependency layer until `pyproject.toml` or `uv.lock` changes, so code edits rebuild in seconds |
| `uv sync --locked` | The build fails if `uv.lock` is out of date, so images are reproducible |
| Non-root user | The application runs as `rag` (uid 1000), not as root |
| `.dockerignore` | Keeps `.env`, `.git` and local data out of the build |

Rebuild after changing code or dependencies:

```bash
docker compose build rag
```

## Where data lives

| Location | Kind | Holds | Survives `down` | Survives `down -v` |
| --- | --- | --- | --- | --- |
| `qdrant_storage` | Named volume | Vectors, chunk text, metadata | Yes | No |
| `phoenix_data` | Named volume | Traces | Yes | No |
| `hf_cache` | Named volume | Downloaded embedding and reranker models | Yes | No |
| `./data` | Folder on your machine | Source documents and evaluation sets | Yes | Yes |

`./data` is mounted into the container at `/app/data`. Put documents in `data/raw/` and the application sees them at `/app/data/raw/`.

## Networking

Inside the Compose network, containers reach each other by service name. From your machine, you use `localhost`.

| From | To reach Qdrant | To reach Phoenix | To reach Ollama |
| --- | --- | --- | --- |
| The `rag` container | `http://qdrant:6333` | `http://phoenix:6006` | `http://host.docker.internal:11434` |
| Your machine | `http://localhost:6333` | `http://localhost:6006` | `http://localhost:11434` |

`docker-compose.yml` sets the container values for you. They override whatever `.env` says, so the same `.env` works inside and outside Docker.

All published ports are bound to `127.0.0.1`. Nothing is reachable from other machines on your network.

| Port | Service |
| --- | --- |
| 6333 | Qdrant HTTP API and dashboard |
| 6334 | Qdrant gRPC |
| 6006 | Phoenix UI and trace collector (HTTP) |
| 4317 | Phoenix trace collector (gRPC) |
| 8001 | Documentation preview |

## GPU and performance

Containers on macOS cannot use the Apple GPU. Two consequences:

- **Ollama runs on the host.** It gets full GPU acceleration there, and the container connects to it over `host.docker.internal`.
- **Embedding and reranking run on the CPU** inside the container. That is fine for the small default models and a learning-sized corpus.

Docker Desktop also limits how much memory containers can use. If model loading fails or is very slow, raise the limit under Settings, Resources.

## Everyday commands

```bash
docker compose up -d                  # start Qdrant and Phoenix
docker compose ps                     # see what is running
docker compose logs -f qdrant         # follow one service's logs
docker compose build rag              # rebuild the application image
docker compose run --rm rag check     # run an application command
docker compose down                   # stop, keep data
docker compose down -v                # stop and delete all stored data
```

## Troubleshooting

??? failure "Cannot connect to the Docker daemon"

    Docker Desktop is not running. Open it and wait until it reports that the engine is running, then try again.

??? failure "`rag check` shows FAIL for Qdrant"

    The service is not up or not healthy yet.

    ```bash
    docker compose up -d
    docker compose ps
    ```

    Qdrant should show `healthy`. If it keeps restarting, read its logs with `docker compose logs qdrant`.

??? failure "`rag check` shows FAIL for Claude"

    `ANTHROPIC_API_KEY` is missing or empty. Check that `.env` exists in the project root and contains the key, with no quotes or spaces around it.

??? failure "`rag check` shows FAIL for Ollama"

    The container cannot reach Ollama on your machine. Confirm that it is running:

    ```bash
    curl http://localhost:11434/api/version
    ```

    If that fails, start it with `ollama serve` or open the Ollama app.

??? failure "Port is already allocated"

    Another program is using one of the ports. Find it with `lsof -i :6333` (replace the port number), then stop that program or change the left-hand port number in `docker-compose.yml`.

??? failure "Build fails with a lockfile error"

    `pyproject.toml` changed without `uv.lock` being updated. Run `uv lock` and build again. See [development](../development.md#dependencies).

??? failure "Code changes do not show up"

    The image contains a copy of the code from when it was built. Run `docker compose build rag` after each change.
