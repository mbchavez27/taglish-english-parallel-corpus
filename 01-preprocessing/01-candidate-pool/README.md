# 01-preprocessing / 01-candidate-pool · Phase 0

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU · **Status:** not built

## Purpose

Turns the raw Shopee reviews into the candidate pool: every review is cleaned and split into 5–25-word sentences, near-duplicates are removed, each token gets a language label from detector v3 (`TL`, `EN`, `MIX`, `NE`, `OTH`, `UNIV`), the k = 1 inclusion rule marks Taglish sentences, and each sentence's code-mixing is described (CMI, switch points, `mix_bin`, `dominant_lang`). This is steps 1–4 of the corpus construction pipeline.

## Inputs

* `data/raw/shopee_reviews.xlsx`
* `data/external/v1-reference/stratum_sizes.csv` (weights for the indicative precision on the AILRIC 2026 gold)
* `data/raw/annotations/v1/` (v1 gold, through `tagenpc.gold`)

## Outputs

* `data/processed/candidate-pool.csv`
* `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv` (the paper's flow table)
* `01-preprocessing/01-candidate-pool/results/inclusion_sensitivity.csv`

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-candidate-pool.ipynb` | cleaning → token language ID → inclusion → mixing description, logging every removal |

Every notebook follows the documentation rule in [`PLAN.md`](../../PLAN.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
