# 01-preprocessing · Preprocessing

Turns the provided Shopee reviews into the v2 candidate pool. Every sentence gets cleaned, language-labelled token by token, checked against the Taglish inclusion rule and described by how much it mixes. There is no collection stage, because the reviews were a provided dataset.

**In:** `data/raw/shopee_reviews.xlsx`  
**Out:** `data/processed/candidate-pool.csv` → `02-corpus-construction`

## Sub-stages

Run in order. Each sub-stage's `README.md` lists its notebooks, inputs and outputs.

| Sub-stage | Phase | What it does |
|---|---|---|
| [`01-candidate-pool`](01-candidate-pool/) | [0](../../docs/specs/phase-0-candidate-pool.md) | cleaning → detector v3 → k = 1 inclusion → CMI, switch points, `mix_bin` |
