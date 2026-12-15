# 04-translation · Phase 4

**Spec:** [`docs/specs/phase-4-task3-translation.md`](../../docs/specs/phase-4-task3-translation.md) · **Hardware:** local GPU + Colab T4 · **Status:** not built

## Purpose

Task 3: translates the frozen test set from Taglish to English with open MT systems (NLLB, opus-mt) and with general vs SEA-LION-tuned LLMs matched in size and quantization. The outputs feed the human evaluation (stage 05) and the metrics (stage 06).

## Inputs

* `corpus/tagenpc-v2/test.csv` (stage 03)

## Outputs

* `data/interim/task3/<system>__<prompt>.jsonl`
* `outputs/results/task3_generation_log.csv`
* `outputs/results/run_manifest.json`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-task3-translate-nllb.ipynb` | NLLB-200 and opus-mt via CTranslate2 / transformers |
| `02-task3-translate-llm.ipynb` | general and SEA-LION LLMs, greedy decoding, resume-safe |

Every notebook follows the documentation rule in [`docs/specs/README.md`](../../docs/specs/README.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
