# 03-benchmark / 02-extra-tasks · Phase 7 (optional)

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + Colab T4 · **Status:** not built

## Purpose

Extends the benchmark beyond MT: Task 1 (Taglish identification on the `02-detector-validation` gold), Task 2 (Taglish sentiment, fine-tuned XLM-R vs zero-shot LLMs) and Task 4 (English→Taglish generation).

## Inputs

* `data/processed/detector_gold.csv` (`02-detector-validation`)
* `corpus/tagenpc/` (`03-parallel-set`)

## Outputs

* `data/interim/task{1,2,4}/`
* `03-benchmark/02-extra-tasks/results/task{1,2,4}_results.csv`

## Scripts (planned)

| Script | What it does |
|---|---|
| `task1_taglish_id.py` | sentence-level Taglish identification |
| `task2_xlmr_finetune.py` | XLM-R fine-tuning (Colab T4) |
| `task2_sentiment_llm.py` | zero-shot LLM sentiment |
| `task4_en_to_taglish.py` | English→Taglish generation |
| `tasks_1_2_4_results.py` | combined results tables |

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
