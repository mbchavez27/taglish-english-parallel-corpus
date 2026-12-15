# 02-corpus-construction / 03-parallel-set · Phase 3

**Spec:** [`docs/specs/phase-3-parallel-sentiment-set.md`](../../../docs/specs/phase-3-parallel-sentiment-set.md) · **Hardware:** local CPU + Colab T4 + annotators · **Status:** not built

## Purpose

Builds the core resource: 5,000 Taglish sentences, each with a human-verified English translation, a 5-point sentiment label, the sentiment-carrying language and a mixed flag, split into a frozen class-balanced test set and train/dev sets. This is step 6 of the pipeline.

## Inputs

* `data/processed/candidate-pool.csv` (`01-candidate-pool`)
* human `not_taglish` judgements (`02-detector-validation`)

## Outputs

* `corpus/tagenpc-v2/{train,dev,test}.csv`
* `data/interim/silver_sentiment.csv`, `data/interim/qwen_prefill.jsonl`
* `outputs/results/parallel_agreement.csv`, `corpus_v2_statistics.csv`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-silver-sentiment.ipynb` | silver sentiment labels for stratification |
| `02-parallel-set-sample.ipynb` | stratified sampling and split assignment |
| `03-qwen-prefill.ipynb` | Qwen2.5-7B draft translations and sentiment suggestions (Colab T4) |
| `04-annotation-export.ipynb` | annotation sheets with planted controls |
| `05-merge-annotations-splits.ipynb` | import, adjudication, splits and release files |

Every notebook follows the documentation rule in [`docs/specs/README.md`](../../../docs/specs/README.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
