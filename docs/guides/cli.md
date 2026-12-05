---
description: The rag command line, with the commands that exist today and the ones planned.
---

# Command line

The application is driven through one command, `rag`. Each stage of the pipeline gets its own subcommand as it is built.

## Running commands

=== "Docker"

    ```bash
    docker compose run --rm rag <command>
    ```

    Starts a fresh container, runs the command and removes the container.

=== "Host, with uv"

    ```bash
    uv run rag <command>
    ```

    Runs on your machine. Qdrant must still be running in Docker.

A shell alias keeps Docker commands short:

```bash
alias rag='docker compose run --rm rag'
rag check
```

The examples below use the short form.

## Available now

### `rag check` <span class="status status--done">Available</span> { #rag-check data-toc-label="rag check" }

Shows the active settings and tests that the services they point to are reachable.

```bash
rag check
```

```text
rag 0.1.0
  LLM provider:    claude
  Embedding model: BAAI/bge-small-en-v1.5
  Reranker model:  BAAI/bge-reranker-base

  [ok  ] Qdrant: http://qdrant:6333
  [ok  ] Claude: model claude-haiku-5-5, ANTHROPIC_API_KEY is set
```

| Check | Passes when |
| --- | --- |
| Qdrant | Its readiness endpoint answers |
| Claude | `ANTHROPIC_API_KEY` is set. The API is not called. |
| Ollama | The Ollama server answers. Checked only when `LLM_PROVIDER=ollama`. |

Exit code `0` means every check passed. Exit code `1` means at least one failed, which makes the command usable in scripts.

### `rag --help` <span class="status status--done">Available</span> { #rag-help data-toc-label="rag --help" }

Lists the commands.

```bash
rag --help
```

## Planned

!!! note "Not built yet"

    The commands below are the planned interface. Their names and options may change as each phase is implemented. The [roadmap](../roadmap.md) shows which phase adds each one.

### `rag ingest` <span class="status status--planned">Phase 1</span> { #rag-ingest data-toc-label="rag ingest" }

Loads documents, chunks and embeds them, and stores them in Qdrant.

```bash
rag ingest data/raw/
```

### `rag ask` <span class="status status--planned">Phase 1</span> { #rag-ask data-toc-label="rag ask" }

Answers a question from the ingested documents, with citations.

```bash
rag ask "What does the refund policy say about digital goods?"
```

Compare providers on the same question:

```bash
docker compose run --rm -e LLM_PROVIDER=ollama rag ask "..."
```

### `rag search` <span class="status status--planned">Phase 1</span> { #rag-search data-toc-label="rag search" }

Shows the retrieved chunks and their scores without generating an answer. Useful for debugging retrieval on its own.

```bash
rag search "refund policy digital goods"
```

### `rag eval` <span class="status status--planned">Phase 2</span> { #rag-eval data-toc-label="rag eval" }

Runs the golden question set and prints a table of metrics.

```bash
rag eval data/eval/golden.jsonl
```

See the [evaluation](evaluation.md) guide for what is measured.
