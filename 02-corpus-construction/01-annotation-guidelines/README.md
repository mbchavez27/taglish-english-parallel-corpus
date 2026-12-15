# 02-corpus-construction / 01-annotation-guidelines · Phase 1

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + annotators · **Status:** not built

## Purpose

Writes the three annotation guidelines every later phase uses (Taglish definition, sentiment, translation checklist) and tests them on a 50-item practice round, so the rules are explicit and measured before any real batch goes out.

## Inputs

* `data/processed/candidate-pool.csv` (`01-candidate-pool`)
* `02-corpus-construction/01-annotation-guidelines/prior/` (earlier codebook and translation guidelines, the starting point)

## Outputs

* `02-corpus-construction/01-annotation-guidelines/{taglish_definition,sentiment_guidelines,translation_checklist}.md`
* `02-corpus-construction/01-annotation-guidelines/batches/`
* `02-corpus-construction/01-annotation-guidelines/results/practice_agreement.csv`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-practice-round.ipynb` | draws the practice items, exports the sheets, then scores agreement |

Every notebook follows the documentation rule in [`PLAN.md`](../../PLAN.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
