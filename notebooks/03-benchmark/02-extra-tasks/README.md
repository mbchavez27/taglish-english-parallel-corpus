# 03-benchmark / 02-extra-tasks · Phase 7 (optional)

**Spec:** [`docs/specs/phase-7-tasks-1-2-4.md`](../../../docs/specs/phase-7-tasks-1-2-4.md) · **Hardware:** local CPU + Colab T4 · **Status:** not built

## Purpose

Extends the benchmark beyond MT: Task 1 (Taglish identification on the `02-detector-validation` gold), Task 2 (Taglish sentiment, fine-tuned XLM-R vs zero-shot LLMs) and Task 4 (English→Taglish generation).

## Inputs

* `data/processed/detector_gold_v2.csv` (`02-detector-validation`)
* `corpus/tagenpc-v2/` (`03-parallel-set`)

## Outputs

* `data/interim/task{1,2,4}/`
* `outputs/results/task{1,2,4}_results.csv`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-task1-taglish-id.ipynb` | sentence-level Taglish identification |
| `02-task2-xlmr-finetune.ipynb` | XLM-R fine-tuning (Colab T4) |
| `03-task2-sentiment-llm.ipynb` | zero-shot LLM sentiment |
| `04-task4-en-to-taglish.ipynb` | English→Taglish generation |
| `05-tasks-1-2-4-results.ipynb` | combined results tables |

Every notebook follows the documentation rule in [`docs/specs/README.md`](../../../docs/specs/README.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
