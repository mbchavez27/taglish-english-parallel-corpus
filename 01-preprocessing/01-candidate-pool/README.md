# 01-preprocessing / 01-candidate-pool · Phase 0

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU · **Status:** built

## Purpose

Turns the raw Shopee reviews into the candidate pool: every review is cleaned and split into 5–25-word sentences, near-duplicates are removed, each token gets a language label from detector v3 (`TL`, `EN`, `MIX`, `NE`, `UNIV`, `UNK`), the k = 1 inclusion rule marks Taglish sentences, and each sentence's code-mixing is described (CMI, switch points, `mix_bin`, `dominant_lang`). This is steps 1–4 of the corpus construction pipeline.

## Inputs

* `data/raw/shopee_reviews.xlsx`
* `data/external/v1-reference/stratum_sizes.csv` (weights for the indicative precision on the AILRIC 2026 gold)
* `data/raw/annotations/v1/` (v1 gold, through `tagenpc.gold`)

## Outputs

* `data/processed/candidate-pool.csv`
* `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv` (the paper's flow table)
* `01-preprocessing/01-candidate-pool/results/inclusion_sensitivity.csv` and `mix_distribution.csv`
* `figures/cmi_distribution.png`

## Results

61,478 sentences in the pool, **45,897 Taglish** at k = 1. Indicative P / R / F1 on the AILRIC 2026
gold: 0.919 / 0.982 / 0.949. Mix bins: 15.5% low, 47.5% mid, 37.0% high. Details are in the
notebook and [`SPEC.md`](SPEC.md).

## Notebooks

| Notebook | What it does |
|---|---|
| `01-candidate-pool.ipynb` | cleaning → token language ID → inclusion → mixing description, logging every removal |

Every notebook follows the documentation rule in [`PLAN.md`](../../PLAN.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
