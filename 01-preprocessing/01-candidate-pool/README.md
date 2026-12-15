# 01-preprocessing / 01-candidate-pool · Phase 0

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU · **Status:** built; `oth_max` pending your review of `review/oth_review.csv`

## Purpose

Turns the raw Shopee reviews into the candidate pool: every review is cleaned and split into 5–25-word sentences, near-duplicates are removed, each token gets a language label from detector v3 (`TL`, `EN`, `MIX`, `NE`, `OTH`, `UNIV`, `UNK`), the k = 1 inclusion rule marks Taglish sentences, and each sentence's code-mixing is described (CMI, switch points, `mix_bin`, `dominant_lang`). This is steps 1–4 of the corpus construction pipeline.

## Inputs

* `data/raw/shopee_reviews.xlsx`
* `data/external/v1-reference/stratum_sizes.csv` (weights for the indicative precision on the AILRIC 2026 gold)
* `data/raw/annotations/v1/` (v1 gold, through `tagenpc.gold`)

## Outputs

* `data/processed/candidate-pool.csv`
* `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv` (the paper's flow table)
* `01-preprocessing/01-candidate-pool/results/inclusion_sensitivity.csv` and `mix_distribution.csv`
* `figures/cmi_distribution.png`
* `review/oth_review.csv`: the sentences a person reviews to choose `oth_max`

## Results

61,478 sentences in the pool, **45,889 Taglish** at k = 1. Indicative P / R / F1 on the AILRIC 2026
gold: 0.919 / 0.981 / 0.949. Mix bins: 15.5% low, 47.5% mid, 37.0% high. Details are in the
notebook and [`SPEC.md`](SPEC.md).

## To finish this stage

Open `review/oth_review.csv`, write `y` (mostly another language) or `n` in `is_other_language`
for each row, then run `make reproduce`. The notebook picks `oth_max` from your answers.

## Notebooks

| Notebook | What it does |
|---|---|
| `01-candidate-pool.ipynb` | cleaning → token language ID → inclusion → mixing description, logging every removal |

Every notebook follows the documentation rule in [`PLAN.md`](../../PLAN.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
