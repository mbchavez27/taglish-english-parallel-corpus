# 02-corpus-construction / 03-parallel-set · Phase 3

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + Colab T4 + annotators · **Status:** not built

## Purpose

Builds the gold parallel corpus: 5,000 Taglish sentences, each with a human-verified English translation and a gold sentiment label (`positive` / `negative` / `neutral` / `mixed`, as in SentiTaglish) that the preservation benchmark compares translations against. The frozen test set is 500 per sentiment class, balanced by mixing level, with at least 200 sentences containing a `MIX` word. This is step 6 of the pipeline.

## Inputs

* `data/processed/candidate-pool.csv` (`01-candidate-pool`)
* human `not_taglish` judgements (`02-detector-validation`)

## Outputs

* `corpus/tagenpc/{train,dev,test}.csv`
* `data/interim/silver_sentiment.csv`, `data/interim/qwen_prefill.jsonl`
* `02-corpus-construction/03-parallel-set/results/parallel_agreement.csv`, `corpus_v2_statistics.csv`

## Scripts (planned)

| Script | What it does |
|---|---|
| `silver_sentiment.py` | silver sentiment labels, only to over-sample negative and neutral test candidates |
| `parallel_set_sample.py` | stratified sampling and split assignment |
| `qwen_prefill.py` | Qwen2.5-7B draft translations and sentiment suggestions (Colab T4) |
| `annotation_export.py` | annotation sheets with planted controls |
| `merge_annotations_splits.py` | import, adjudication, splits and release files |

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
