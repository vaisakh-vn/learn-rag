---
description: Every setting the project reads, its default value and how values are resolved.
---

# Configuration

All settings are read from environment variables. For local use, they come from a `.env` file in the project root.

```bash
cp .env.example .env
```

Settings are defined and validated in `src/rag/config.py`. An invalid value, such as an unknown provider, stops the application at start-up with a clear error.

## How a value is resolved

The first source that provides a value wins.

```mermaid
flowchart LR
    A[1. Environment variable] --> B[2. .env file] --> C[3. Default in config.py]
```

!!! info "Inside Docker Compose"

    `docker-compose.yml` sets `QDRANT_URL`, `OLLAMA_HOST` and `PHOENIX_COLLECTOR_ENDPOINT` as environment variables, so the application reaches the other containers by name. These override `.env`. The values in `.env` for those three apply only when you run the application directly on your machine.

## Settings

### Generation

| Variable | Default | Purpose |
| --- | --- | --- |
| `LLM_PROVIDER` | `claude` | Which model writes the answers: `claude` or `ollama` |
| `ANTHROPIC_API_KEY` | none | Required when `LLM_PROVIDER=claude` |
| `CLAUDE_MODEL` | `claude-haiku-5-5` | Claude model used for answers |
| `OLLAMA_MODEL` | `gemma3:12b` | Local model used for answers |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |

### Retrieval models

| Variable | Default | Purpose |
| --- | --- | --- |
| `EMBEDDING_MODEL` | `BAAI/bge-small-en-v1.5` | Sentence-transformers model that embeds chunks and questions |
| `RERANKER_MODEL` | `BAAI/bge-reranker-base` | Cross-encoder that reranks retrieved chunks |

!!! warning "Changing the embedding model"

    Vectors from different embedding models are not comparable, and often differ in size. After changing `EMBEDDING_MODEL`, the collection must be rebuilt by ingesting the documents again.

### Vector database

| Variable | Default | Purpose |
| --- | --- | --- |
| `QDRANT_URL` | `http://localhost:6333` | Qdrant address |
| `QDRANT_COLLECTION` | `documents` | Collection that holds the chunks |

### Chunking and retrieval

| Variable | Default | Purpose |
| --- | --- | --- |
| `CHUNK_SIZE` | `512` | Chunk size in tokens |
| `CHUNK_OVERLAP` | `64` | Tokens shared by neighbouring chunks |
| `RETRIEVE_TOP_K` | `20` | Candidates fetched before reranking |
| `RERANK_TOP_N` | `5` | Chunks passed to the model |

These four are the main levers for retrieval quality. Change one at a time and compare [evaluation](evaluation.md) results before and after.

### Tracing

| Variable | Default | Purpose |
| --- | --- | --- |
| `PHOENIX_COLLECTOR_ENDPOINT` | `http://localhost:6006` | Where traces are sent |

## Common changes

=== "Use a local model"

    ```bash title=".env"
    LLM_PROVIDER=ollama
    OLLAMA_MODEL=gemma3:12b
    ```

    Ollama must be running on your machine. See [getting started](../getting-started.md#use-a-local-model-instead-of-claude).

=== "Use a stronger Claude model"

    ```bash title=".env"
    LLM_PROVIDER=claude
    CLAUDE_MODEL=claude-sonnet-5-5
    ```

    Haiku is the fastest and cheapest. Larger models cost more per answer.

=== "Override for one command"

    ```bash
    docker compose run --rm -e LLM_PROVIDER=ollama rag check
    ```

    The `-e` flag sets a variable for that run only.

## Check the active settings

```bash
docker compose run --rm rag check
```

The output shows the provider and models in use, and whether each service is reachable.

## Secrets

- `.env` is ignored by git and excluded from the Docker image.
- The API key is stored as a secret type in code, so it is masked if settings are printed or logged.
- `.env.example` is the template that is committed. It must never contain a real key.
