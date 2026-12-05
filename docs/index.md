---
title: Learn RAG
description: A Retrieval-Augmented Generation system built from scratch, to learn how RAG really works.
hide:
  - navigation
  - toc
---

<div class="hero" markdown>

<span class="eyebrow">Retrieval-Augmented Generation</span>

# Learn RAG by building it

A complete RAG system written from scratch. Every stage is built by hand, so nothing is hidden inside a framework, and every change is measured.

[Get started](getting-started.md){ .md-button .md-button--primary }
[How RAG works](concepts/how-rag-works.md){ .md-button }

</div>

!!! info "Project status: setup done, pipeline not started"

    The Docker stack, typed settings and a `rag check` command exist today. The RAG pipeline itself is being built in phases. Pages mark clearly what exists and what is planned, and the [roadmap](roadmap.md) tracks progress.

## The pipeline

A question passes through five stages before it becomes an answer. Each one is a separate, replaceable piece of code.

<ol class="pipeline">
  <li><strong>Retrieve</strong><span>Dense and keyword search over the vector database</span></li>
  <li><strong>Fuse</strong><span>Merge both result lists with Reciprocal Rank Fusion</span></li>
  <li><strong>Rerank</strong><span>Re-score the candidates with a cross-encoder</span></li>
  <li><strong>Build prompt</strong><span>Combine the question with the best chunks</span></li>
  <li><strong>Generate</strong><span>Answer with citations, from Claude or Ollama</span></li>
</ol>

The [architecture](concepts/architecture.md) page shows both flows as diagrams.

## Explore

<div class="grid cards" markdown>

-   :material-rocket-launch:{ .lg .middle } **Getting started**

    ---

    Clone the repo, start the Docker stack and confirm that everything is wired up.

    [:octicons-arrow-right-24: Set up the project](getting-started.md)

-   :material-lightbulb-on-outline:{ .lg .middle } **How RAG works**

    ---

    What problem RAG solves, how a question becomes a grounded answer, and where it usually goes wrong.

    [:octicons-arrow-right-24: Read the concepts](concepts/how-rag-works.md)

-   :material-sitemap-outline:{ .lg .middle } **Architecture**

    ---

    The ingestion and query flows, stage by stage, with the tool chosen for each and the reason.

    [:octicons-arrow-right-24: See the design](concepts/architecture.md)

-   :material-docker:{ .lg .middle } **Docker setup**

    ---

    How the image is built, what each service does, where data is stored, and how to fix common problems.

    [:octicons-arrow-right-24: Understand the stack](guides/docker.md)

-   :material-chart-line:{ .lg .middle } **Evaluation**

    ---

    The metrics that tell you whether retrieval or generation is at fault, with worked examples.

    [:octicons-arrow-right-24: Measure quality](guides/evaluation.md)

-   :material-map-marker-path:{ .lg .middle } **Roadmap**

    ---

    Eight phases, from a naive baseline to advanced techniques. Each ends with something that runs.

    [:octicons-arrow-right-24: Follow the plan](roadmap.md)

</div>

## Why build it from scratch

Frameworks such as LangChain and LlamaIndex get a demo working in an afternoon. They also hide the decisions that determine quality: how documents are split, how results are ranked, and what ends up in the prompt.

This project takes the slower route on purpose.

<div class="grid two" markdown>

!!! abstract "Hand-written pipeline"

    Chunking, retrieval, fusion, reranking and prompting are plain Python that you can read from top to bottom.

!!! abstract "Industry-standard tools around it"

    A real vector database, a reranker, tracing, typed configuration, tests and Docker, as used in production systems.

!!! abstract "Measured, not guessed"

    An evaluation set is built before any improvement is made, so each technique earns its place with numbers.

!!! abstract "Runs on your machine"

    Everything is local. Answers come from Claude Haiku by default, or from a local model through Ollama.

</div>

## The stack at a glance

| Concern | Tool |
| --- | --- |
| Language and packaging | Python 3.12, uv |
| Embeddings | sentence-transformers, `BAAI/bge-small-en-v1.5` |
| Vector database | Qdrant |
| Keyword search | BM25 |
| Reranking | Cross-encoder, `BAAI/bge-reranker-base` |
| Generation | Claude Haiku by default, or a local model through Ollama |
| Evaluation | Hand-written retrieval metrics, Ragas |
| Tracing | Arize Phoenix |
| Runtime | Docker Compose |

The reasons behind each choice are on the [architecture](concepts/architecture.md#tech-stack) page.
