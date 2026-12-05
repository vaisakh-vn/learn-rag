---
description: Clone the project, start the Docker stack and confirm that everything is wired up.
---

# Getting started

This page takes you from an empty folder to a running stack: the vector database, the tracing UI and the application image, with a command that confirms they can talk to each other.

## Prerequisites

| Requirement | Needed for | Notes |
| --- | --- | --- |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) | Everything | Must be running before you start |
| Anthropic API key | The default answer model, Claude Haiku | Create one in the [Claude Console](https://platform.claude.com) |
| [Ollama](https://ollama.com) | Optional | Only if you want answers from a local model |
| [uv](https://docs.astral.sh/uv/) | Optional | Only to run linting, type checks and tests on your machine |

The project is developed on an Apple Silicon Mac. Linux should work too.

## Install

### 1. Clone the repository

```bash
git clone https://github.com/vaisakh-vn/learn-rag.git
cd learn-rag
```

### 2. Create your settings file

```bash
cp .env.example .env
```

Open `.env` and add your key:

```bash
ANTHROPIC_API_KEY=sk-ant-...
```

!!! warning "Keep `.env` private"

    `.env` is listed in `.gitignore` and `.dockerignore`, so it is never committed and never copied into the image. Do not remove it from either file.

### 3. Start the services

```bash
docker compose up -d
```

This starts Qdrant and Phoenix in the background. The first run downloads their images.

### 4. Build the application image

```bash
docker compose build rag
```

### 5. Check the setup

```bash
docker compose run --rm rag check
```

`rag check` prints the active settings and tests each service. A working setup looks like this:

```text
rag 0.1.0
  LLM provider:    claude
  Embedding model: BAAI/bge-small-en-v1.5
  Reranker model:  BAAI/bge-reranker-base

  [ok  ] Qdrant: http://qdrant:6333
  [ok  ] Claude: model claude-haiku-5-5, ANTHROPIC_API_KEY is set
```

The command exits with an error code if any line shows `FAIL`.

!!! note "What the Claude check covers"

    It confirms that a key is present. It does not call the API, so a mistyped key still passes here.

## What is running

| Service | Address | What you can do there |
| --- | --- | --- |
| Qdrant dashboard | <http://localhost:6333/dashboard> | Browse collections and stored vectors |
| Phoenix | <http://localhost:6006> | Inspect traces of retrieval and LLM calls |

Both are bound to `127.0.0.1`, so they are reachable from your machine only.

## Use a local model instead of Claude

Answers can come from a model running on your own machine through Ollama.

Containers on macOS cannot use the Apple GPU. Ollama therefore runs directly on the Mac, and the application container connects to it.

```bash
brew install ollama
ollama serve              # or open the Ollama app
ollama pull gemma3:12b
```

Switch the provider in `.env`:

```bash
LLM_PROVIDER=ollama
```

Or override it for a single command:

```bash
docker compose run --rm -e LLM_PROVIDER=ollama rag check
```

## Stop the stack

```bash
docker compose down        # stop the services, keep the data
docker compose down -v     # stop and delete stored vectors, traces and cached models
```

## Next steps

<div class="grid cards" markdown>

-   :material-lightbulb-on-outline:{ .lg .middle } **Understand the idea**

    ---

    [:octicons-arrow-right-24: How RAG works](concepts/how-rag-works.md)

-   :material-tune:{ .lg .middle } **Change the settings**

    ---

    [:octicons-arrow-right-24: Configuration](guides/configuration.md)

-   :material-docker:{ .lg .middle } **Something not working?**

    ---

    [:octicons-arrow-right-24: Docker troubleshooting](guides/docker.md#troubleshooting)

</div>
