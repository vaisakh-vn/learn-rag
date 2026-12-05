---
description: What Retrieval-Augmented Generation is, how a question becomes a grounded answer, and where it usually fails.
---

# How RAG works

## The problem

A language model answers from what it learned during training. That creates three limits:

- It does not know your private documents.
- It does not know anything that happened after its training ended.
- When it lacks a fact, it may produce a confident answer that is wrong. This is called a hallucination.

Retraining a model each time a document changes is slow and expensive. RAG is the practical alternative.

## The idea

Retrieval-Augmented Generation (RAG) gives the model the relevant text at the moment a question is asked.

1. **Retrieve.** Search a knowledge base for passages related to the question.
2. **Augment.** Place those passages in the prompt, next to the question.
3. **Generate.** Ask the model to answer using only those passages, and to cite them.

It works like an open-book exam. The model does not need to remember the facts. It needs to read the right pages and answer from them.

## A worked example

Suppose the knowledge base holds a company handbook, and someone asks:

> How many days of parental leave do new employees get?

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant S as RAG system
    participant V as Vector database
    participant M as Language model

    U->>S: How many days of parental leave do new employees get?
    S->>V: Search for passages similar to the question
    V-->>S: Top passages from the handbook
    S->>M: Question + passages + "answer only from these"
    M-->>S: Answer with a citation
    S-->>U: Answer and its source
```

The answer that comes back is grounded in a passage the user can open and check. If the handbook changes, only the stored passages are updated. The model stays the same.

## Two flows

A RAG system has two separate jobs that run at different times.

=== "Ingestion (offline)"

    Runs whenever documents are added or changed.

    1. **Load** files and extract their text.
    2. **Chunk** the text into passages.
    3. **Embed** each chunk into a vector that captures its meaning.
    4. **Store** vectors, text and metadata in a vector database.

=== "Query (per question)"

    Runs every time someone asks something.

    1. **Embed** the question with the same model.
    2. **Retrieve** the most similar chunks.
    3. **Rerank** them so the best ones come first.
    4. **Build a prompt** from the question and the top chunks.
    5. **Generate** an answer with citations.

The [architecture](architecture.md) page covers each stage in detail.

## Why retrieval is the hard part

If retrieval returns the wrong passages, the model cannot produce a correct grounded answer, however capable it is. Most quality problems in RAG systems trace back to retrieval, so this project spends most of its effort there.

Two ways of searching complement each other:

| | Dense retrieval | Sparse retrieval |
| --- | --- | --- |
| How it works | Compares embedding vectors | Matches keywords, for example with BM25 |
| Good at | Meaning, paraphrases, synonyms | Exact terms, names, codes, IDs |
| Weak at | Rare words and identifiers | Different wording for the same idea |

Combining both is called hybrid search, and it usually beats either one alone.

## Where RAG goes wrong

When an answer is bad, the cause is usually one of these. Knowing which one tells you what to fix.

| Failure | What happens | Where to look |
| --- | --- | --- |
| Bad chunking | The answer is split across two chunks, or buried in a large one | Chunk size, overlap, splitting strategy |
| Missed retrieval | The right chunk exists but is not in the results | Embedding model, hybrid search, query rewriting |
| Poor ranking | The right chunk is retrieved but ranked too low to be used | Reranking, top-k settings |
| Ignored context | The right chunk is in the prompt but the model answers from memory | Prompt wording, grounding instructions |
| No answer exists | The knowledge base does not contain the answer, and the model invents one | Abstention: allow "I don't know" |
| Stale index | The document changed but the stored chunks did not | Incremental re-ingestion |

The [evaluation](../guides/evaluation.md) guide shows how to tell these apart with metrics.

## RAG compared with the alternatives

| Approach | How it adds knowledge | Best when |
| --- | --- | --- |
| RAG | Retrieves relevant text for each question | Knowledge is large, changes often, or answers must cite sources |
| Long context | Puts whole documents into the prompt | The material is small enough to fit and is read in full |
| Fine-tuning | Trains the model further on your data | You need a style, format or skill, more than facts |

These are not exclusive. Many systems combine them.

## Next

Continue to the [architecture](architecture.md) to see how this project implements each stage, or look up a term in the [glossary](glossary.md).
