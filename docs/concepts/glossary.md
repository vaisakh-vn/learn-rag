---
description: Short definitions of the RAG terms used across this project.
---

# Glossary

Terms used across the project, in plain language.

## Documents and chunks

Chunk
:   A passage of a document, small enough to embed and to fit several into one prompt.

Chunk overlap
:   Text repeated at the end of one chunk and the start of the next, so a sentence that falls on a boundary is whole in at least one of them.

Metadata
:   Facts stored with a chunk, such as its source file, section heading or date. Used to filter results and to build citations.

Ingestion
:   The offline process of loading documents, chunking them, embedding the chunks and storing them.

## Retrieval

Embedding
:   A list of numbers (a vector) that represents the meaning of a text. Texts with similar meaning have vectors that are close together.

Vector database
:   A database built to store vectors and find the ones nearest to a query vector quickly. This project uses Qdrant.

Dense retrieval
:   Search by embedding similarity. Good at meaning and paraphrase, weak on exact terms and identifiers.

Sparse retrieval
:   Keyword-based search. Good at exact terms, blind to synonyms.

BM25
:   The standard keyword ranking formula. It scores a document higher when it contains the query's words often, and when those words are rare across the collection.

Hybrid search
:   Dense and sparse retrieval combined. Usually better than either alone.

Reciprocal Rank Fusion (RRF)
:   A way to merge several ranked lists. Each item scores by its position in each list, so the lists' raw scores never need to be comparable.

Bi-encoder
:   A model that embeds the query and each document separately. Fast, because document vectors are computed once in advance. Used for first-stage retrieval.

Cross-encoder
:   A model that reads the query and one document together and outputs a relevance score. Slow and accurate, so it is used to rerank a short list.

Reranking
:   Re-scoring the retrieved candidates with a more accurate model, then keeping only the best few.

Top-k
:   The number of results kept at a stage, for example the 20 candidates from retrieval or the 5 chunks sent to the model.

## Query techniques

Query rewriting
:   Using a model to turn a vague or conversational question into a clear, self-contained search query.

Multi-query expansion
:   Generating several phrasings of a question, searching with each, and merging the results.

HyDE
:   Hypothetical Document Embeddings. A model writes a plausible answer first, and the search uses that answer's embedding in place of the question's.

Contextual retrieval
:   Adding a short description of the surrounding document to each chunk before it is embedded, so the chunk makes sense on its own.

## Generation

Context window
:   The amount of text a model can read in one request.

Grounding
:   Restricting the model to the supplied passages and asking it to cite them.

Citation
:   A pointer from a statement in the answer to the chunk that supports it.

Hallucination
:   A statement in the answer that the supplied context does not support.

Abstention
:   Declining to answer when the context does not contain the answer.

## Evaluation

Golden dataset
:   A set of questions with their expected source chunks and reference answers, used to score the system.

Recall@k
:   Of the chunks that should be found, the fraction that appears in the top k results.

MRR
:   Mean Reciprocal Rank. Measures how high the first relevant result is ranked, averaged over all questions.

nDCG
:   Normalized Discounted Cumulative Gain. Measures whether more relevant results are ranked above less relevant ones.

Faithfulness
:   Whether every claim in the answer is supported by the retrieved context.

Answer relevance
:   Whether the answer addresses the question that was asked.

Tracing
:   Recording each step of a request, with its inputs, outputs and timing, so one query can be inspected end to end.
