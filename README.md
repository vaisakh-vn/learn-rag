# Rag

A Retrieval-Augmented Generation (RAG) system built from scratch, as a way to learn how RAG really works.

The goal is understanding, so every stage of the pipeline is written by hand on top of small, focused libraries. No orchestration framework (LangChain, LlamaIndex) hides the mechanics. The tools around the pipeline are the ones used in industry: a real vector database, a reranker, an evaluation suite, tracing, tests and typed configuration.

Everything runs on a local machine with Docker. Nothing here is set up for deployment.

**Documentation: [vaisakh-vn.github.io/learn-rag](https://vaisakh-vn.github.io/learn-rag/)**. The site explains the concepts, the architecture and each guide in more depth than this README.

> **Status: project setup done, pipeline not started.** The Docker stack, typed settings and a `rag check` command exist. No RAG code has been written yet. Sections marked "planned" describe the target design, and the [roadmap](#roadmap) tracks what exists.

## Contents

- [What RAG is](#what-rag-is)
- [Architecture](#architecture)
- [Tech stack](#tech-stack)
- [Roadmap](#roadmap)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Usage](#usage)
- [Project structure](#project-structure)
- [Evaluation](#evaluation)
- [Development](#development)
- [Key concepts](#key-concepts)
- [Further reading](#further-reading)

## What RAG is

A language model only knows what was in its training data. RAG gives it access to your own documents at question time:

1. Search a knowledge base for passages relevant to the question.
2. Put those passages into the prompt.
3. Ask the model to answer using only those passages, and to cite them.

This keeps answers grounded in sources you control, lets you update knowledge without retraining a model, and makes answers checkable.

Most of the difficulty is in step 1. If retrieval returns the wrong passages, no model can produce a correct grounded answer. That is why this project spends most of its effort on retrieval and on measuring it.

## Architecture

There are two separate flows. Ingestion runs offline whenever documents change. Querying runs once per question.

```
INGESTION (offline)

  documents ──► load ──► chunk ──► embed ──► vector DB (Qdrant)
  (md, txt,     parse     split     dense      vectors + text
   pdf)         to text   + meta    vectors    + metadata


QUERY (per question)

  question
     │
     ▼
  query transform          rewrite, expand (optional)
     │
     ├──► dense search     embedding similarity ──┐
     │                                            ├──► fuse (RRF)
     └──► sparse search    BM25 keywords ─────────┘        │
                                                           ▼
                                                        rerank
                                                    (cross-encoder)
                                                           │
                                                           ▼
                                                     build prompt
                                                  (question + top chunks)
                                                           │
                                                           ▼
                                                   LLM (Claude or Ollama)
                                                           │
                                                           ▼
                                                  answer with citations
```

Every stage sits behind a small interface, so one part can be swapped or measured without touching the others.

## Tech stack

| Concern | Tool | Why |
| --- | --- | --- |
| Language | Python 3.12 | The standard language for RAG tooling |
| Packaging | [uv](https://docs.astral.sh/uv/) | Fast, reproducible environments with a lockfile |
| Containers | Docker and Docker Compose | One command starts the whole stack, with pinned versions |
| Config | pydantic-settings and `.env` | Typed, validated settings |
| Parsing | Plain text and Markdown first, `pypdf` for PDFs | Start simple, add layout-aware parsing later |
| Chunking | Written by hand | Chunking is one of the biggest quality levers, so it is worth understanding |
| Embeddings | [sentence-transformers](https://sbert.net), `BAAI/bge-small-en-v1.5` | Runs locally on Apple Silicon, free, strong for its size |
| Vector database | [Qdrant](https://qdrant.tech/documentation/) in Docker | Widely used in production, supports metadata filters and hybrid search |
| Keyword search | BM25 via `rank-bm25` | Catches exact terms that embeddings miss |
| Fusion | Reciprocal Rank Fusion, written by hand | Simple and robust way to merge ranked lists |
| Reranking | Cross-encoder, `BAAI/bge-reranker-base` | Large precision gain on the final top results |
| Generation | Claude Haiku through the Claude API by default, or a local model via [Ollama](https://ollama.com) | Switchable with one setting, so the two can be compared |
| Evaluation | Hand-written retrieval metrics, [Ragas](https://docs.ragas.io) for answer quality | Changes are judged by numbers, not by impressions |
| Tracing | [Arize Phoenix](https://phoenix.arize.com) in Docker, via OpenTelemetry | See every retrieval and LLM call for a query |
| Interfaces | Typer CLI, FastAPI service | CLI for learning, API as the production-style entry point |
| Quality | ruff, mypy, pytest | Linting, formatting, type checks, tests |

Model names are defaults and are set in configuration. Embedding and local LLM models change quickly, so check the [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard) and the Ollama library before settling on one.

## Roadmap

Each phase ends with something that runs and something that is measured. Later phases are only worth doing once the earlier ones have numbers to compare against.

### Phase 0: Project setup

- [x] `pyproject.toml` and `uv.lock` with ruff, mypy, pytest
- [x] `Dockerfile` for the application
- [x] `docker-compose.yml` for Qdrant, Phoenix and the application
- [x] Typed settings and `.env.example`
- [x] `rag check` command that tests the setup
- [x] Documentation site, published with GitHub Pages
- [ ] A small corpus of documents in `data/raw/`

### Phase 1: Naive RAG baseline

The simplest thing that works end to end.

- [ ] Load text and Markdown files
- [ ] Fixed-size chunking with overlap
- [ ] Embed chunks and store them in Qdrant
- [ ] Top-k dense retrieval
- [ ] Grounded prompt and answer generation with source citations
- [ ] CLI: `rag ingest` and `rag ask`

### Phase 2: Evaluation

Build the measuring tools before improving anything.

- [ ] Golden dataset: questions, expected source chunks, reference answers
- [ ] Retrieval metrics: Recall@k, MRR, nDCG
- [ ] Answer metrics: faithfulness and answer relevance
- [ ] `rag eval` command that prints a results table
- [ ] Record the baseline numbers from Phase 1

### Phase 3: Better retrieval

- [ ] Chunking strategies: recursive, and structure-aware by heading
- [ ] BM25 keyword search
- [ ] Hybrid search with Reciprocal Rank Fusion
- [ ] Cross-encoder reranking
- [ ] Metadata filtering (source, date, section)
- [ ] Measure each change against the baseline

### Phase 4: Query understanding

- [ ] Query rewriting for vague or conversational questions
- [ ] Multi-query expansion
- [ ] HyDE (search with a hypothetical answer)
- [ ] Follow-up questions that use chat history

### Phase 5: Generation quality

- [ ] Provider interface with Claude and Ollama implementations
- [ ] Streaming responses
- [ ] Reliable citations that map back to chunks
- [ ] Abstention: say "I don't know" when the context does not contain the answer
- [ ] Context ordering and token budgeting

### Phase 6: Production practices

- [ ] FastAPI service with a streaming endpoint
- [ ] Tracing of every stage in Phoenix
- [ ] Idempotent, incremental ingestion (content hashes, no duplicate chunks)
- [ ] PDF ingestion
- [ ] Embedding and response caching
- [ ] Unit and integration tests, plus the evaluation run as a regression check

### Phase 7: Advanced topics (optional)

- [ ] Contextual retrieval (add document context to each chunk before embedding)
- [ ] Agentic RAG, where the model decides when and what to search
- [ ] Parent-document and sentence-window retrieval
- [ ] Rebuild the pipeline in LlamaIndex or LangChain and compare

## Getting started

### Prerequisites

| Requirement | Notes |
| --- | --- |
| Docker Desktop | Runs the application, Qdrant and Phoenix. It must be running. |
| Anthropic API key | Needed for the default provider, Claude. Create one in the [Claude Console](https://platform.claude.com). |
| [Ollama](https://ollama.com) | Optional. Only needed for the local LLM provider. |
| [uv](https://docs.astral.sh/uv/) | Optional. Only needed to run linting, type checks and tests on the host. |

Developed on an Apple Silicon Mac. Linux should work too.

### Installation

```bash
git clone <repo-url>
cd Rag

# Create your local settings file, then add your ANTHROPIC_API_KEY to it
cp .env.example .env

# Start Qdrant and Phoenix in the background
docker compose up -d

# Build the application image
docker compose build rag

# Confirm everything is wired up
docker compose run --rm rag check
```

`rag check` prints the active settings and tests each service. With a key in `.env` it should look like this:

```
rag 0.1.0
  LLM provider:    claude
  Embedding model: BAAI/bge-small-en-v1.5
  Reranker model:  BAAI/bge-reranker-base

  [ok  ] Qdrant: http://qdrant:6333
  [ok  ] Claude: model claude-haiku-5-5, ANTHROPIC_API_KEY is set
```

The check for Claude only confirms that a key is present. It does not call the API.

Local services, once running:

| Service | URL |
| --- | --- |
| Qdrant dashboard | http://localhost:6333/dashboard |
| Phoenix traces | http://localhost:6006 |
| RAG API docs (planned, Phase 6) | http://localhost:8000/docs |

### How the Docker setup works

| Piece | What it does |
| --- | --- |
| `Dockerfile` | Two-stage build. The first stage installs locked dependencies with uv. The second holds only Python and the virtual environment, and runs as a non-root user. |
| `qdrant` service | Vector database. Data is kept in the `qdrant_storage` volume. |
| `phoenix` service | Tracing UI and collector. Data is kept in the `phoenix_data` volume. |
| `rag` service | The application. It is not a long-running server yet, so `docker compose up` does not start it. Each `docker compose run --rm rag <command>` starts a fresh container and removes it afterwards. |
| `./data` | Mounted into the container at `/app/data`, so documents on your Mac are visible to the application. |
| `hf_cache` volume | Keeps downloaded embedding and reranker models, so they are fetched once. |

All ports are bound to `127.0.0.1`, so the services are not reachable from other machines.

Rebuild the image after changing code or dependencies:

```bash
docker compose build rag
```

### Using a local model instead of Claude

Containers on macOS cannot use the Apple GPU, so Ollama runs directly on the Mac and the container connects to it.

```bash
brew install ollama
ollama serve              # or open the Ollama app
ollama pull gemma3:12b
```

Then set `LLM_PROVIDER=ollama` in `.env`, or override it for one command:

```bash
docker compose run --rm -e LLM_PROVIDER=ollama rag check
```

For the same reason, embedding and reranking inside the container run on the CPU. That is fine for the small default models and a learning-sized corpus.

## Configuration

All settings are read from environment variables or `.env`. Never commit `.env`.

| Variable | Default | Purpose |
| --- | --- | --- |
| `LLM_PROVIDER` | `claude` | `claude` or `ollama` |
| `ANTHROPIC_API_KEY` | none | Required when `LLM_PROVIDER=claude` |
| `CLAUDE_MODEL` | `claude-haiku-5-5` | Claude model used for answers. Haiku is the fastest and cheapest. |
| `OLLAMA_MODEL` | `gemma3:12b` | Local model used for answers |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server address |
| `EMBEDDING_MODEL` | `BAAI/bge-small-en-v1.5` | Sentence-transformers model |
| `RERANKER_MODEL` | `BAAI/bge-reranker-base` | Cross-encoder model |
| `QDRANT_URL` | `http://localhost:6333` | Vector database address |
| `QDRANT_COLLECTION` | `documents` | Collection name |
| `CHUNK_SIZE` | `512` | Chunk size in tokens |
| `CHUNK_OVERLAP` | `64` | Overlap between neighbouring chunks, in tokens |
| `RETRIEVE_TOP_K` | `20` | Candidates fetched before reranking |
| `RERANK_TOP_N` | `5` | Chunks passed to the LLM |
| `PHOENIX_COLLECTOR_ENDPOINT` | `http://localhost:6006` | Where traces are sent |

Inside Docker Compose, `QDRANT_URL`, `OLLAMA_HOST` and `PHOENIX_COLLECTOR_ENDPOINT` are overridden in `docker-compose.yml` so the application reaches the other containers by name. The values in `.env` for those three only apply when running on the host.

Changing `EMBEDDING_MODEL` changes the vector size and meaning, so the collection must be rebuilt with a fresh `rag ingest`.

## Usage

Every command runs in a container through `docker compose run --rm rag`.

Available now:

```bash
# Show settings and test the services
docker compose run --rm rag check

# List commands
docker compose run --rm rag --help
```

Planned, from Phase 1 onwards unless noted:

```bash
# Index everything in data/raw/
docker compose run --rm rag ingest data/raw/

# Ask a question
docker compose run --rm rag ask "What does the refund policy say about digital goods?"

# Ask with the other provider, for comparison
docker compose run --rm -e LLM_PROVIDER=ollama rag ask "..."

# Show the retrieved chunks and scores without generating an answer
docker compose run --rm rag search "refund policy digital goods"

# Run the evaluation set (Phase 2)
docker compose run --rm rag eval data/eval/golden.jsonl
```

The API (Phase 6) will be added to `docker-compose.yml` as a long-running service on port 8000.

A shell alias keeps the commands short:

```bash
alias rag='docker compose run --rm rag'
rag check
```

## Project structure

Files marked ✓ exist. The rest is the planned layout.

```
Rag/
├── README.md                ✓
├── pyproject.toml           ✓ dependencies and tool settings
├── uv.lock                  ✓ exact dependency versions
├── Dockerfile               ✓ application image
├── docker-compose.yml       ✓ Qdrant, Phoenix, the application and docs preview
├── mkdocs.yml               ✓ documentation site settings
├── docs/                    ✓ documentation pages
├── .github/workflows/       ✓ publishes the docs to GitHub Pages
├── .dockerignore            ✓
├── .env.example             ✓
├── data/
│   ├── raw/                 ✓ source documents (git-ignored)
│   └── eval/                ✓ golden question sets
├── src/rag/
│   ├── config.py            ✓ typed settings
│   ├── cli.py               ✓ Typer commands
│   ├── models.py            # Document, Chunk, SearchResult, Answer
│   ├── ingest/
│   │   ├── loaders.py       # file to text
│   │   ├── chunking.py      # chunking strategies
│   │   └── pipeline.py      # load, chunk, embed, store
│   ├── embed/
│   │   └── embedder.py      # sentence-transformers wrapper
│   ├── store/
│   │   └── qdrant.py        # collection setup, upsert, search
│   ├── retrieve/
│   │   ├── dense.py         # vector search
│   │   ├── sparse.py        # BM25
│   │   ├── fusion.py        # Reciprocal Rank Fusion
│   │   ├── rerank.py        # cross-encoder
│   │   └── query.py         # rewriting, expansion, HyDE
│   ├── generate/
│   │   ├── base.py          # LLM provider interface
│   │   ├── claude.py
│   │   ├── ollama.py
│   │   └── prompts.py       # grounded answer prompt
│   ├── eval/
│   │   ├── metrics.py       # Recall@k, MRR, nDCG
│   │   └── runner.py
│   ├── tracing.py           # OpenTelemetry setup
│   └── api.py               # FastAPI app
├── tests/                   ✓
└── notebooks/               # experiments and write-ups
```

## Evaluation

RAG quality has two parts, and they are measured separately. When an answer is wrong, the first question is always whether retrieval failed or generation failed.

**Retrieval: did the right chunks come back?**

| Metric | Question it answers |
| --- | --- |
| Recall@k | Of the chunks that should be found, what fraction is in the top k? |
| MRR | How high is the first relevant chunk ranked? |
| nDCG@k | Are the most relevant chunks ranked above less relevant ones? |

**Generation: given those chunks, is the answer good?**

| Metric | Question it answers |
| --- | --- |
| Faithfulness | Is every claim in the answer supported by the retrieved context? |
| Answer relevance | Does the answer address the question that was asked? |
| Abstention accuracy | Does the system decline when the context has no answer? |

The golden dataset lives in `data/eval/golden.jsonl`, one question per line:

```json
{"question": "...", "expected_sources": ["policy.md#refunds"], "reference_answer": "..."}
```

Results are recorded here as phases complete, so the effect of each technique is visible.

| Configuration | Recall@5 | MRR | Faithfulness | Answer relevance |
| --- | --- | --- | --- | --- |
| Phase 1: naive baseline | – | – | – | – |
| + recursive chunking | – | – | – | – |
| + hybrid search | – | – | – | – |
| + reranking | – | – | – | – |

## Development

Managing the stack:

```bash
docker compose up -d       # start Qdrant and Phoenix
docker compose build rag   # rebuild the application image
docker compose logs -f     # follow service logs
docker compose down        # stop the services, keep the data
docker compose down -v     # stop and delete all stored vectors, traces and cached models
```

Code quality tools run on the host and need uv (`brew install uv`). uv installs Python 3.12 itself, so the system Python is not used.

```bash
uv sync                    # create .venv with all dependencies
uv run ruff check .        # lint
uv run ruff format .       # format
uv run mypy src            # type check
uv run pytest              # tests
uv run rag check           # run the CLI on the host, without Docker
```

After changing dependencies in `pyproject.toml`, run `uv lock` and commit `uv.lock`. The image build fails if the two are out of sync, which keeps builds reproducible.

### Documentation site

The pages live in `docs/` as Markdown and are built with Material for MkDocs. Preview them with live reload at http://localhost:8001:

```bash
docker compose --profile docs up docs
```

Pushing to `main` publishes the site to GitHub Pages through `.github/workflows/docs.yml`.

Conventions:

- One change at a time, measured with `rag eval` before and after.
- Each pipeline stage is a plain function or small class with typed inputs and outputs.
- Tests that need Qdrant are marked as integration tests and skipped when it is not running.

## Key concepts

| Term | Meaning |
| --- | --- |
| Chunk | A passage of a document, small enough to embed and to fit several into a prompt |
| Embedding | A vector that represents the meaning of a text. Similar texts have nearby vectors. |
| Dense retrieval | Search by embedding similarity. Good at meaning, weak on exact terms and IDs. |
| Sparse retrieval | Keyword search such as BM25. Good at exact terms, blind to synonyms. |
| Hybrid search | Dense and sparse search combined, usually better than either alone |
| RRF | Reciprocal Rank Fusion. Merges ranked lists using ranks only, so scores need no calibration. |
| Bi-encoder | Embeds query and document separately. Fast, used for first-stage retrieval. |
| Cross-encoder | Reads query and document together. Slow and accurate, used to rerank a short list. |
| Top-k | The number of results kept at a stage |
| Grounding | Restricting the model to the supplied context, with citations |
| Hallucination | A claim in the answer that the context does not support |
| HyDE | Generate a hypothetical answer, then search with its embedding |
| Context window | The amount of text a model can read in one request |

## Further reading

- [Anthropic: Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval), a clear walkthrough of hybrid search, reranking and chunk context with measured results
- [Claude API documentation](https://platform.claude.com/docs)
- [Qdrant documentation](https://qdrant.tech/documentation/)
- [Sentence Transformers documentation](https://sbert.net)
- [Ragas documentation](https://docs.ragas.io)
- [MTEB embedding leaderboard](https://huggingface.co/spaces/mteb/leaderboard)
- Lewis et al., 2020, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", the paper that introduced the term

## License

Personal learning project. No license has been chosen yet.
