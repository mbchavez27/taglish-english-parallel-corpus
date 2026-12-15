# 01-preprocessing / 01-candidate-pool · Phase 0

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU · **Status:** built

## Purpose

Turns the raw Shopee reviews into the candidate pool: every review is cleaned and split into 5–25-word sentences, near-duplicates are removed, each token gets a language label from the detector (`TL`, `EN`, `MIX`, `NE`, `UNIV`, `UNK`), the k = 1 inclusion rule marks Taglish sentences, and each sentence's code-mixing is described (CMI, switch points, `mix_bin`, `dominant_lang`). This is steps 1–4 of the corpus construction pipeline.

## Inputs

* `data/raw/shopee_reviews.xlsx`

## Outputs

* `data/processed/candidate-pool.csv`
* `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv` (the paper's flow table)
* `01-preprocessing/01-candidate-pool/results/inclusion_sensitivity.csv` and `mix_distribution.csv`
* `figures/cmi_distribution.png`

## Results

61,478 sentences in the pool, **45,897 Taglish** at k = 1 (k = 2: 37,087; k = 3:
26,569; precision and recall come from Phase 2). Mix bins: 15.5% low, 47.5% mid, 37.0% high. Details are in
[`SPEC.md`](SPEC.md).

## Scripts

Run in this order (`make run` does both):

| Script | What it does |
|---|---|
| `build_pool.py` | cleaning → token language ID → inclusion → mixing description; writes the pool and `results/`, logging every removal |
| `plot_cmi.py` | CMI histogram → `figures/cmi_distribution.png` |

```bash
uv run python 01-preprocessing/01-candidate-pool/build_pool.py
uv run python 01-preprocessing/01-candidate-pool/plot_cmi.py
```

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
