# Hybrid Matcher Evaluation Report

## 1. Overview

### Objective

The objective of this evaluation is to compare the Hybrid Matcher against the existing Baseline Matcher using the development evaluation dataset.

The evaluation focuses on ranking quality using two information retrieval metrics:

- NDCG@10
- Precision@5

### Evaluation Dataset

- Dataset: `data/dev_eval.jsonl`
- Total records: 70
- Total ranking groups: 13
- Groups with multiple candidates: 13
- Singleton groups excluded from ranking evaluation: 38

## 2. Evaluation Results

### Baseline Matcher

- Average NDCG@10: 0.8383
- Average Precision@5: 0.5077
- Ranking groups evaluated: 13

### Hybrid Matcher

- Average NDCG@10: 0.8305
- Average Precision@5: 0.5077
- Ranking groups evaluated: 13

### Performance Comparison

| Metric | Baseline | Hybrid |
|---|---:|---:|
| Average NDCG@10 | 0.8383 | 0.8305 |
| Average Precision@5 | 0.5077 | 0.5077 |
| Ranking Groups | 13 | 13 |

### Initial Observation

The Hybrid Matcher achieved the same Precision@5 as the Baseline Matcher but a slightly lower NDCG@10.

The evaluation does not demonstrate a ranking performance improvement over the Baseline Matcher.

## 3. Ranking Comparison

The ranking comparison script evaluated 13 multi-candidate groups.

Results:

- Changed rankings: 8
- Unchanged rankings: 5

### Observations

The Hybrid Matcher changed candidate ordering in 8 out of 13 groups.

Some examples:

1. Java Backend: Baseline ranked BE-015 first, while Hybrid ranked BE-020 first.
2. PyTorch ML: Baseline ranked AI-005 first, while Hybrid ranked AI-013 first.
3. TensorFlow ML: Baseline ranked AI-030 first, while Hybrid ranked AI-025 first.
4. Frontend React: Baseline ranked FE-027 first, while Hybrid ranked FE-017 first.

A changed ranking does not necessarily indicate an improvement. Ranking quality must be judged against relevance labels and evaluation metrics.

## 4. Error Analysis

### TensorFlow ML Ranking Example

Job description:

ML Engineer requiring Python, TensorFlow and model deployment.

Baseline ranking:

1. AI-030 — Relevance score: 3
2. AI-025 — Relevance score: 1

Hybrid ranking:

1. AI-025 — Relevance score: 1
2. AI-030 — Relevance score: 3

### Identified Issue

Both candidates received equal mandatory skill coverage and experience alignment scores.

However, TF-IDF text similarity favored AI-025 because of lexical overlap between the resume and job description.

The TF-IDF approach measures word-level similarity and may not reliably distinguish the quality of deployment evidence.

### Conclusion

This example demonstrates a limitation of lexical text similarity. It is one observed error and should not be generalized to all ranking groups.

## 5. Evaluation Limitations

The evaluation has several limitations:

1. The development dataset contains only 70 records.
2. Only 13 multi-candidate ranking groups were available for evaluation.
3. 38 singleton groups were excluded because ranking metrics require multiple candidates.
4. Some ranking groups contain identical relevance labels, limiting their ability to distinguish ranking quality.
5. The current TF-IDF similarity component measures lexical overlap rather than deep semantic relevance.
6. The evaluation results do not establish that the Hybrid Matcher performs better than the Baseline Matcher.

## 6. Final Conclusion

The Hybrid Matcher was successfully implemented and evaluated against the existing Baseline Matcher.

The implementation passed:

- 30 dedicated Hybrid Matcher tests.
- 74 total regression tests.

Evaluation results:

- Baseline NDCG@10: 0.8383
- Hybrid NDCG@10: 0.8305
- Baseline Precision@5: 0.5077
- Hybrid Precision@5: 0.5077

The Hybrid Matcher produced different rankings in 8 of the 13 evaluated groups.

However, it did not demonstrate an improvement over the Baseline Matcher on the current development dataset.

The implementation is functional and tested, but further evaluation on a larger and more diverse dataset is needed before making performance improvement claims.

## 7. Reproducibility

The following commands were used to run the evaluation:

```powershell
python -m scripts.evaluate_baseline
python -m scripts.evaluate_hybrid
python -m scripts.compare_rankings
```

The full regression test suite was executed using:

```powershell
pytest -v
```

## 8. Final Status

**Implementation:** Completed

**Dedicated Tests:** Passed (30 tests)

**Regression Tests:** Passed (74 tests)

**Baseline Evaluation:** Completed

**Hybrid Evaluation:** Completed

**Ranking Comparison:** Completed

**Evaluation Report:** Completed

**Overall Finding:** The Hybrid Matcher is implemented and tested, but performance improvement over the Baseline Matcher has not been demonstrated on the current development dataset.