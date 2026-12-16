# 02-corpus-construction / 03-parallel-set · Phase 3

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + Colab T4 + annotators · **Status:** in progress (silver sentiment built and run)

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

## Run silver sentiment

```bash
uv run python 02-corpus-construction/03-parallel-set/silver_sentiment.py   # auto: CUDA, then Apple MPS, then CPU
make checksums   # then copy data/interim/silver_sentiment.csv to the shared folder
```

Run once; the output is frozen and the script refuses to overwrite it without `--force`. Other
machines can use `--device cuda` (e.g. a GTX 1050 Ti) or `--device cpu`. Devices can differ in the
last decimal, which is why probabilities are rounded and the file is frozen once.

## Results

**Silver sentiment** (2026-12-16, MPS, 1.5 min), `results/silver_class_counts.csv`:

| Silver label | low | mid | high | total | with a `MIX` word |
|---|---|---|---|---|---|
| negative | 1,221 | 4,451 | 3,499 | 9,171 | 485 |
| neutral | 1,341 | 3,476 | 2,579 | 7,396 | 573 |
| positive | 4,567 | 13,864 | 10,899 | 29,330 | 1,444 |

Every test cell (class × mixing level) has well over the ~167 needed, and the smallest `MIX` cell
(negative × low, 95) covers its ~23 quota. **Caution:** a spot-check shows the model is weak on
Taglish (e.g. "Saktong sakto sa anak ko" → negative), so silver precision per class must be
measured (from the practice round's gold sentiment) before setting the over-sample multipliers.

