---
description: How RAG quality is measured in this project, with worked examples for each retrieval metric.
---

# Evaluation

Without measurement, tuning a RAG system is guesswork. A change that makes one answer better often makes three others worse, and you only notice the one you were looking at.

This project builds its evaluation tools in Phase 2, before any improvement to retrieval. Every later change is judged against the baseline.

!!! info "Planned"

    The evaluation code is not built yet. This page describes the approach and the metrics it will use.

## Two things to measure

RAG quality has two parts. They are measured separately, because they fail for different reasons and are fixed in different places.

```mermaid
flowchart LR
    Q([Question]) --> R[Retrieval]
    R --> C[Retrieved chunks]
    C --> G[Generation]
    G --> A([Answer])
    R -. measured by .-> RM[Recall@k, MRR, nDCG]
    G -. measured by .-> GM[Faithfulness,<br/>answer relevance]
```

When an answer is wrong, the first question is always: **were the right chunks retrieved?**

- If not, it is a retrieval problem. No prompt change will fix it.
- If they were, it is a generation problem. Better retrieval will not fix it.

## The golden dataset

A golden dataset is a list of questions for which you already know the right sources and the right answer. It lives in `data/eval/golden.jsonl`, one question per line.

```json
{"question": "How long do refunds take?", "expected_sources": ["policy.md#refunds"], "reference_answer": "Five to seven business days."}
```

| Field | Used for |
| --- | --- |
| `question` | The input to the system |
| `expected_sources` | The chunks that should be retrieved. Used by retrieval metrics. |
| `reference_answer` | The correct answer. Used by answer metrics. |

A good set is small and varied. Include easy lookups, questions that need two chunks, questions with unusual wording, and questions the documents cannot answer.

## Retrieval metrics

These compare the retrieved chunks with `expected_sources`. They are simple enough to write by hand, which this project does.

### Recall@k

Of the chunks that should be found, what fraction is in the top k?

A question has 2 expected chunks. The top 5 results contain 1 of them.

| | Value |
| --- | --- |
| Expected chunks | 2 |
| Found in the top 5 | 1 |
| **Recall@5** | 1 ÷ 2 = **0.50** |

Recall is the most important retrieval metric for RAG. A chunk that is not retrieved cannot be used.

### MRR (Mean Reciprocal Rank)

How high is the first relevant chunk ranked? Each question scores 1 divided by the rank of its first relevant result. MRR is the average over all questions.

| Question | Rank of first relevant chunk | Score |
| --- | --- | --- |
| A | 1 | 1 ÷ 1 = 1.00 |
| B | 3 | 1 ÷ 3 = 0.33 |
| C | Not found | 0 |
| **MRR** | | (1.00 + 0.33 + 0) ÷ 3 = **0.44** |

### nDCG@k (Normalized Discounted Cumulative Gain)

Are the most relevant chunks ranked above less relevant ones? A relevant chunk counts for more the higher it appears. The score is divided by the best possible score for that question, so it always falls between 0 and 1.

Use it when the order within the top k matters, and when some chunks are more relevant than others.

### Reading them together

| Symptom | Likely meaning | Try |
| --- | --- | --- |
| Low Recall@k | The right chunks are not being found | Hybrid search, a better embedding model, different chunking |
| Good recall, low MRR | The right chunks are found but ranked low | Reranking |
| Good Recall@20, low Recall@5 | Candidates are fine, the final cut loses them | Reranking, or a larger `RERANK_TOP_N` |

## Generation metrics

These judge the answer itself. They need a model to act as the judge, so this project uses [Ragas](https://docs.ragas.io) for them.

| Metric | Question it answers | Low score means |
| --- | --- | --- |
| Faithfulness | Is every claim in the answer supported by the retrieved chunks? | The model is adding facts of its own |
| Answer relevance | Does the answer address the question that was asked? | The answer drifts or is evasive |
| Abstention accuracy | Does the system decline when the documents have no answer? | It invents answers instead of saying "I don't know" |

!!! tip "Judge scores are estimates"

    A model-based judge can be wrong. Read a sample of the low-scoring answers yourself before trusting a number.

## The workflow

1. Run the evaluation and record the baseline.
2. Make **one** change.
3. Run the evaluation again.
4. Keep the change only if the numbers improve.
5. Write the result in the table below.

## Results

Results are added here as phases complete, so the effect of each technique is visible.

| Configuration | Recall@5 | MRR | Faithfulness | Answer relevance |
| --- | --- | --- | --- | --- |
| Phase 1: naive baseline | – | – | – | – |
| + recursive chunking | – | – | – | – |
| + hybrid search | – | – | – | – |
| + reranking | – | – | – | – |

## Tracing

Metrics tell you *that* something is wrong. Traces show *where*.

Phoenix records each step of a query: the search that ran, the chunks that came back with their scores, the exact prompt, and the model's reply. Once tracing is wired in (Phase 6), open <http://localhost:6006> to inspect any single question end to end.
