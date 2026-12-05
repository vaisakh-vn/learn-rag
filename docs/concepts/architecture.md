---
description: The ingestion and query flows of the project, stage by stage, with the tool chosen for each.
---

# Architecture

The system has two flows. Ingestion prepares documents ahead of time. Querying answers a question using what ingestion stored.

Every stage sits behind a small interface, so one part can be swapped or measured without touching the others.

!!! info "Design, not yet code"

    This page describes the target design. The pipeline stages are built phase by phase. See the [roadmap](../roadmap.md) for what exists.

## Ingestion flow

Runs offline, whenever documents are added or changed.

```mermaid
flowchart LR
    A[/Documents<br/>md, txt, pdf/] --> B[Load<br/>extract text]
    B --> C[Chunk<br/>split + metadata]
    C --> D[Embed<br/>dense vectors]
    D --> E[(Qdrant<br/>vectors, text, metadata)]
```

| Stage | What it does | Tool | Module |
| --- | --- | --- | --- |
| Load | Reads files and extracts plain text | Standard library, `pypdf` for PDFs | `rag/ingest/loaders.py` |
| Chunk | Splits text into passages and attaches source metadata | Written by hand | `rag/ingest/chunking.py` |
| Embed | Turns each chunk into a vector | sentence-transformers | `rag/embed/embedder.py` |
| Store | Saves vectors, text and metadata | Qdrant | `rag/store/qdrant.py` |

Ingestion will be idempotent: running it twice on the same files must not create duplicate chunks. Each chunk gets an ID derived from a hash of its content and source.

## Query flow

Runs once per question.

```mermaid
flowchart TD
    Q([Question]) --> T[Query transform<br/>rewrite, expand]
    T --> D[Dense search<br/>embedding similarity]
    T --> S[Sparse search<br/>BM25 keywords]
    D --> F[Fuse<br/>Reciprocal Rank Fusion]
    S --> F
    F --> R[Rerank<br/>cross-encoder]
    R --> P[Build prompt<br/>question + top chunks]
    P --> L[Generate<br/>Claude or Ollama]
    L --> A([Answer with citations])
```

| Stage | What it does | Tool | Module |
| --- | --- | --- | --- |
| Query transform | Rewrites vague questions, expands them into variants | LLM call | `rag/retrieve/query.py` |
| Dense search | Finds chunks whose vectors are close to the question's | Qdrant | `rag/retrieve/dense.py` |
| Sparse search | Finds chunks that share keywords with the question | BM25 | `rag/retrieve/sparse.py` |
| Fuse | Merges the two ranked lists into one | Reciprocal Rank Fusion, written by hand | `rag/retrieve/fusion.py` |
| Rerank | Re-scores the candidates by reading question and chunk together | Cross-encoder | `rag/retrieve/rerank.py` |
| Build prompt | Assembles the question and the best chunks, within a token budget | Written by hand | `rag/generate/prompts.py` |
| Generate | Produces the answer and its citations | Claude or Ollama | `rag/generate/` |

### Why two retrieval stages

Retrieval is split into a fast first stage and a slow, accurate second stage.

- **First stage: recall.** Dense and sparse search scan the whole collection quickly and return about 20 candidates. The aim is to not miss the right chunk.
- **Second stage: precision.** The cross-encoder reads each candidate together with the question and keeps the best 5. It is too slow to run on the whole collection, and much better at judging relevance.

### Switchable generation

Generation sits behind one provider interface with two implementations.

```mermaid
flowchart LR
    P[Prompt] --> I{{LLM provider}}
    I -->|LLM_PROVIDER=claude| C[Claude API<br/>claude-haiku-5-5]
    I -->|LLM_PROVIDER=ollama| O[Ollama on the host<br/>local model]
```

One setting chooses between them, so the same question can be answered by both and compared.

## Tech stack

| Concern | Tool | Why |
| --- | --- | --- |
| Language | Python 3.12 | The standard language for RAG tooling |
| Packaging | [uv](https://docs.astral.sh/uv/) | Fast, reproducible environments with a lockfile |
| Containers | Docker and Docker Compose | One command starts the whole stack, with pinned versions |
| Config | pydantic-settings and `.env` | Typed, validated settings |
| Parsing | Plain text and Markdown first, `pypdf` for PDFs | Start simple, add layout-aware parsing later |
| Chunking | Written by hand | One of the biggest quality levers, so it is worth understanding |
| Embeddings | [sentence-transformers](https://sbert.net), `BAAI/bge-small-en-v1.5` | Runs locally, free, strong for its size |
| Vector database | [Qdrant](https://qdrant.tech/documentation/) | Widely used in production, supports metadata filters and hybrid search |
| Keyword search | BM25 via `rank-bm25` | Catches exact terms that embeddings miss |
| Fusion | Reciprocal Rank Fusion, written by hand | A simple and robust way to merge ranked lists |
| Reranking | Cross-encoder, `BAAI/bge-reranker-base` | Large precision gain on the final results |
| Generation | Claude Haiku by default, or a local model via [Ollama](https://ollama.com) | Switchable with one setting |
| Evaluation | Hand-written retrieval metrics, [Ragas](https://docs.ragas.io) | Changes are judged by numbers |
| Tracing | [Arize Phoenix](https://phoenix.arize.com), via OpenTelemetry | See every retrieval and LLM call for a query |
| Interfaces | Typer CLI, FastAPI service | CLI for learning, API as the production-style entry point |
| Quality | ruff, mypy, pytest | Linting, formatting, type checks, tests |

Model names are defaults and can be changed in [configuration](../guides/configuration.md). Embedding and local models change quickly, so check the [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) and the Ollama library before settling on one.

## How the services fit together

```mermaid
flowchart LR
    subgraph Host[Your machine]
        CLI[Terminal]
        OL[Ollama<br/>optional]
        subgraph Docker[Docker Compose network]
            APP[rag<br/>application]
            QD[(qdrant)]
            PH[phoenix]
        end
    end
    CL[Claude API]

    CLI -->|docker compose run| APP
    APP --> QD
    APP -.->|traces| PH
    APP -->|default| CL
    APP -.->|optional| OL
```

The [Docker setup](../guides/docker.md) guide explains each service.

## Design principles

- **One stage, one module.** Each stage is a plain function or small class with typed inputs and outputs.
- **Measure before improving.** The evaluation set is built in Phase 2, before any retrieval improvement.
- **One change at a time.** A change is kept only if the numbers improve.
- **No framework in the core.** Libraries do one job each. The pipeline that connects them is this project's own code.
