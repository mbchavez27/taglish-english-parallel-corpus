# AILRIC 2026 reference data

Small facts about the AILRIC 2026 release (tag `ailric-2026`, called v1 in the specs) that the
current pipeline still needs. They were derived once from the tagged files and are not regenerated
on `main`.

| File | Content | Derived from |
|---|---|---|
| `stratum_sizes.csv` | sentences in the AILRIC 2026 62,366-sentence pool per (`v1_label`, `v2_label`) | `ailric-2026:data/processed/sentence-pool.csv` |

The AILRIC 2026 gold samples were drawn by v1 detector label, so `tagenpc.evaluation.stratified_prf` weights them
with these sizes. Phase 0 uses this for its indicative precision on that gold.
