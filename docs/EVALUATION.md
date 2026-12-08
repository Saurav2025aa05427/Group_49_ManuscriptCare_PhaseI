# Evaluation Plan

## Metrics

| Metric | Definition | Current local result |
|---|---|---|
| Intent accuracy | Correct intent predictions / holdout utterances | 0.900 on 40-test-utterance holdout |
| Task success rate | Valid workflows completed / valid workflows attempted | 1.000 in the scripted valid workflow |
| Context retention | Multi-turn references resolved without repeating the ID | 1.000 in the automated multi-turn test |
| Invalid-action safety | Invalid actions rejected without changing state / invalid actions tested | 1.000 in automated negative tests |
| Clarification success | Ambiguous/missing-context requests receiving clarification / requests tested | Covered by automated ambiguity and missing-context tests |

## Intent-classification protocol

- Dataset: 157 synthetic utterances across 9 intents.
- Split: stratified 75% train / 25% holdout.
- Random seed: 42.
- Features: TF-IDF word unigrams/bigrams + character n-grams (3–5) with `FeatureUnion`.
- Classifier: scikit-learn Logistic Regression, `C=2.0`, `max_iter=3000`, `random_state=42`.
- Online inference: one user utterance per prediction; no batching or quantization is used.
- External model/API: none.

## Required scenario evidence

At least five normal scenarios and at least two negative/edge cases are required by the assignment. Include one multi-turn case where the manuscript ID is supplied in an earlier turn and reused later.

## Workflow-safety validation

The workflow layer is deterministic and rejects out-of-order actions. Treatment-plan creation returns `PENDING_APPROVAL`, while completed backend actions return `SUCCESS`; invalid actions return `REJECTED`, unavailable manuscripts return `FAILED`, and ambiguous requests return `CLARIFICATION_REQUIRED`.
