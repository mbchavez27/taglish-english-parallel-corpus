# 04-evaluation / 01-human-eval · Phase 5

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + annotators · **Status:** not built

## Purpose

Collects human judgements of translation adequacy and sentiment preservation for three representative systems. These are the primary Task 3 result and the yardstick for the automatic metrics.

## Inputs

* `corpus/tagenpc/test.csv` (`03-parallel-set`)
* `data/interim/task3/` (`01-translation`)
* `02-corpus-construction/01-annotation-guidelines/translation_checklist.md`, `sentiment_guidelines.md` (`01-annotation-guidelines`)

## Outputs

* `data/processed/output_eval_gold.csv`

## Scripts (planned)

| Script | What it does |
|---|---|
| `output_eval_batches.py` | blind, shuffled judgement sheets with controls |
| `output_eval_merge.py` | import and adjudication of the judgements |

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
