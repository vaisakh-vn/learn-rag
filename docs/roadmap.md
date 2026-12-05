---
description: The eight phases of the project, from setup to advanced techniques, with current progress.
---

# Roadmap

The project is built in phases. Each one ends with something that runs and something that is measured. Later phases are only worth doing once the earlier ones have numbers to compare against.

| Phase | Goal | Status |
| --- | --- | --- |
| [0. Project setup](#phase-0-project-setup) | A reproducible environment | <span class="status status--done">Almost done</span> |
| [1. Naive RAG baseline](#phase-1-naive-rag-baseline) | The simplest pipeline that works end to end | <span class="status status--next">Next</span> |
| [2. Evaluation](#phase-2-evaluation) | Tools to measure quality | <span class="status status--planned">Planned</span> |
| [3. Better retrieval](#phase-3-better-retrieval) | Find the right chunks more often | <span class="status status--planned">Planned</span> |
| [4. Query understanding](#phase-4-query-understanding) | Handle vague and conversational questions | <span class="status status--planned">Planned</span> |
| [5. Generation quality](#phase-5-generation-quality) | Grounded, cited, honest answers | <span class="status status--planned">Planned</span> |
| [6. Production practices](#phase-6-production-practices) | API, tracing, incremental ingestion | <span class="status status--planned">Planned</span> |
| [7. Advanced topics](#phase-7-advanced-topics) | Optional techniques to explore | <span class="status status--planned">Optional</span> |

## Phase 0: Project setup

A reproducible environment that anyone can start with one command.

- [x] `pyproject.toml` and `uv.lock` with ruff, mypy, pytest
- [x] `Dockerfile` for the application
- [x] `docker-compose.yml` for Qdrant, Phoenix and the application
- [x] Typed settings and `.env.example`
- [x] `rag check` command that tests the setup
- [x] Documentation site
- [ ] A small corpus of documents in `data/raw/`

## Phase 1: Naive RAG baseline

The simplest thing that works end to end. It will not be good, and that is the point: it gives every later phase something to beat.

- [ ] Load text and Markdown files
- [ ] Fixed-size chunking with overlap
- [ ] Embed chunks and store them in Qdrant
- [ ] Top-k dense retrieval
- [ ] Grounded prompt and answer generation with source citations
- [ ] CLI: `rag ingest`, `rag ask` and `rag search`

**You will learn:** what embeddings are, how a vector database is queried, and how a grounded prompt is put together.

## Phase 2: Evaluation

Build the measuring tools before improving anything.

- [ ] Golden dataset: questions, expected source chunks, reference answers
- [ ] Retrieval metrics: Recall@k, MRR, nDCG
- [ ] Answer metrics: faithfulness and answer relevance
- [ ] `rag eval` command that prints a results table
- [ ] Record the baseline numbers from Phase 1

**You will learn:** how to separate retrieval failures from generation failures. See the [evaluation](guides/evaluation.md) guide.

## Phase 3: Better retrieval

The phase with the largest effect on quality.

- [ ] Chunking strategies: recursive, and structure-aware by heading
- [ ] BM25 keyword search
- [ ] Hybrid search with Reciprocal Rank Fusion
- [ ] Cross-encoder reranking
- [ ] Metadata filtering by source, date and section
- [ ] Measure each change against the baseline

**You will learn:** why dense and sparse search complement each other, and what reranking adds.

## Phase 4: Query understanding

Real questions are often vague, short, or depend on earlier conversation.

- [ ] Query rewriting for vague or conversational questions
- [ ] Multi-query expansion
- [ ] HyDE: search with a hypothetical answer
- [ ] Follow-up questions that use chat history

**You will learn:** when changing the query helps more than changing the index.

## Phase 5: Generation quality

- [ ] Provider interface with Claude and Ollama implementations
- [ ] Streaming responses
- [ ] Reliable citations that map back to chunks
- [ ] Abstention: say "I don't know" when the context does not contain the answer
- [ ] Context ordering and token budgeting

**You will learn:** how prompt design affects grounding, and how to compare two models fairly.

## Phase 6: Production practices

What separates a demo from a system that can be operated.

- [ ] FastAPI service with a streaming endpoint
- [ ] Tracing of every stage in Phoenix
- [ ] Idempotent, incremental ingestion with content hashes and no duplicate chunks
- [ ] PDF ingestion
- [ ] Embedding and response caching
- [ ] Unit and integration tests, plus the evaluation run as a regression check

**You will learn:** observability, idempotency and regression testing for an LLM application.

## Phase 7: Advanced topics

Optional. Each can be explored on its own once the core is solid.

- [ ] Contextual retrieval: add document context to each chunk before embedding
- [ ] Agentic RAG, where the model decides when and what to search
- [ ] Parent-document and sentence-window retrieval
- [ ] Rebuild the pipeline in LlamaIndex or LangChain and compare
