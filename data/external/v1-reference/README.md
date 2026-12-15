# v1 reference data

Small facts about the v1 release (tag `ailric-2026`) that v2 still needs. They were derived once from the
v1 files and are not regenerated on `main`.

| File | Content | Derived from |
|---|---|---|
| `stratum_sizes.csv` | sentences in v1's 62,366-sentence pool per (`v1_label`, `v2_label`) | `ailric-2026:data/processed/sentence-pool.csv` |

The v1 gold samples were drawn by v1 label, so `tagenpc.evaluation.stratified_prf` weights them
with these sizes. Phase 0 uses this for its indicative precision on v1's gold.
