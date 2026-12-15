# 02-corpus-construction / 02-detector-validation · Phase 2

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + annotators · **Status:** not built

## Purpose

Measures the frozen detector v3's precision and recall on a stratified random sample of about 1,500 sentences that annotators judge as Taglish or not. This is step 5 of the pipeline and gives the paper an independent check of the detector, plus the gold for Task 1.

## Inputs

* `data/processed/candidate-pool.csv` (`01-candidate-pool`)
* `02-corpus-construction/01-annotation-guidelines/taglish_definition.md` (`01-annotation-guidelines`)

## Outputs

* `data/processed/detector_gold_v2.csv`
* detector precision, recall, F1, ablation and error tables in `02-corpus-construction/02-detector-validation/results/`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-sample.ipynb` | draws the sample, plants controls and overlap, writes the key and blind sheets |
| `02-evaluate.ipynb` | adjudication, metrics with CIs, error breakdown, ablation and baselines |

Every notebook follows the documentation rule in [`PLAN.md`](../../PLAN.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
