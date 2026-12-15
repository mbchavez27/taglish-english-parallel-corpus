# 03-benchmark / 01-translation · Phase 4

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local GPU + Colab T4 · **Status:** not built

## Purpose

Task 3: translates the frozen test set from Taglish to English with open MT systems (NLLB, opus-mt) and with general vs SEA-LION-tuned LLMs matched in size and quantization. The outputs feed the human evaluation (`01-human-eval`) and the metrics (`02-metrics-and-analysis`).

## Inputs

* `corpus/tagenpc/test.csv` (`03-parallel-set`)

## Outputs

* `data/interim/task3/<system>__<prompt>.jsonl`
* `03-benchmark/01-translation/results/task3_generation_log.csv`
* `data/run_manifest.json`

## Scripts (planned)

| Script | What it does |
|---|---|
| `task3_translate_nllb.py` | NLLB-200 and opus-mt via CTranslate2 / transformers |
| `task3_translate_llm.py` | general and SEA-LION LLMs, greedy decoding, resume-safe |

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
