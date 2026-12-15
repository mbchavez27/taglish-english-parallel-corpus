# 05-human-eval · Phase 5

**Spec:** [`docs/specs/phase-5-human-output-eval.md`](../../docs/specs/phase-5-human-output-eval.md) · **Hardware:** local CPU + annotators · **Status:** not built

## Purpose

Collects human judgements of translation adequacy and sentiment preservation for three representative systems. These are the primary Task 3 result and the yardstick for the automatic metrics.

## Inputs

* `corpus/tagenpc-v2/test.csv` (stage 03)
* `data/interim/task3/` (stage 04)
* `docs/annotation/translation_checklist.md`, `sentiment_guidelines.md` (stage 01)

## Outputs

* `data/processed/output_eval_gold.csv`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-output-eval-batches.ipynb` | blind, shuffled judgement sheets with controls |
| `02-output-eval-merge.ipynb` | import and adjudication of the judgements |

Every notebook follows the documentation rule in [`docs/specs/README.md`](../../docs/specs/README.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
