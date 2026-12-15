# Roadmap

Open work, known limitations and corrections to earlier figures. **Status:** ✅ done · 🟡 partly done ·
⬜ open · ⛔ dropped. Release tasks are tracked in issue #1.

v1 notebooks, data and documents (`DATASHEET.md`, `PROVENANCE.md`) are no longer on `main`.
References to them below point to tag `ailric-2026` (`git checkout ailric-2026`).

## Evaluation

| Item | Status | Where / what |
|---|---|---|
| Detector precision, recall and F1 on an annotated set | 🟡 | ailric-2026: `04-evaluation/01-detection-reliability`: precision (batch false positives), recall (stratum-weighted false-negative audit), F1, bootstrap CIs. Open: precision comes from a non-random batch. The Phase 2 random sample fixes this (`docs/specs/phase-2-detector-validation.md`). |
| Detector ablation | ✅ | ailric-2026: `04-evaluation/04-detector-ablation`. Removing the lexicon or `langid` drops recall to 0.65 / 0.70. The affix rule adds almost nothing. The 2–3-letter skip costs recall (0.971 → 0.985 without it). |
| Improved detector (v2) | 🟡 | v1 + the loanwords `seller`, `order`, `baby`, `rider` and `shopee` counted as English. Precision 0.874 → 0.920, F1 0.920 → 0.947 (ΔF1 +0.027 [+0.022, +0.032]). Found on the evaluation gold, so the Phase 2 detector validation must confirm it. |
| Detector v3 and candidate pool | ✅ | Built in `01-preprocessing/01-candidate-pool`: 61,478 sentences, 45,897 Taglish at k = 1. v2 tagger plus `MIX`, `NE`, `UNIV` and `UNK`, extra cleaning, CMI, switch points and mix bins. No other-language filter: Cebuano is left to the human `not_taglish` check. Phase 2 validates v3. |
| Pipeline flow table | ✅ | `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv`: items in, removed and out at every step from raw reviews to the candidate pool. |
| Inclusion-threshold sensitivity (k = 1, 2, 3) | 🟡 | On v3 tags: 45,897 / 37,087 / 26,569 sentences, and 39,114 under the ≥ 20%-each ratio rule. Indicative F1 on the AILRIC 2026 gold: 0.949 / 0.892 / 0.749 / 0.906, so k = 1 is kept. Phase 2 re-measures it on random gold. |
| Batch 2 (random sample of v2 output, 500 sentences) | ⛔ dropped | Phase 2 replaces it with a stratified random sample (900 for precision, plus the rejected strata for recall), and the batch-2 code and candidates file are removed from `main`. |
| Human evaluation of meaning and sentiment preservation | ⬜ | Humans rate adequacy (1–5) and sentiment of the source and each system's output on a random subset (e.g. 200 pairs × 3 systems). |
| Fair baseline comparison | 🟡 | ailric-2026: `03-benchmark` scores the **uncorrected** Gemma proposal (`mt_proposal`), labels Gemma as the reference source, and leaves the head-to-head to Llama vs Google. Full fix (v2, Phase 3): Qwen drafts the references and humans correct them, and Qwen is never an evaluated system. |
| Significance tests between systems | ✅ | Paired bootstrap (BLEU/chrF), Wilcoxon signed-rank (cosine), McNemar (sentiment preservation), Holm-corrected. |
| Class imbalance (neutral / negative sentiment) | 🟡 | Per-class and macro-averaged sentiment preservation in ailric-2026's `03-benchmark`. The minority classes stay small. |
| Extrinsic use of the corpus | ✅ | ailric-2026: `03-benchmark`, with TagEnPC as an MT test set. Phase 4–6 repeat it for v2. |

## Documentation

| Item | Status | Where / what |
|---|---|---|
| Source of the Shopee dataset | ⬜ | The reviews came from a provided dataset (no collection stage). The v2 datasheet (Phase 8) → Collection: name the provider and their collection procedure. |
| Permission and terms of use | ⬜ | The v2 datasheet (Phase 8) → Permission. |
| Release venue and data licence | ⬜ | The v2 datasheet (Phase 8) → Distribution. |
| Lexicon source and size | 🟡 | ailric-2026's `DATASHEET.md` explains that non-lexicon words are not removed. Their source still needs confirming. |
| Justification for the Tier 3 short-string cutoff | 🟡 | The v1 ablation suggested sending 2–3-letter tokens to `langid` (F1 0.920 → 0.925). But `langid` returns the same score for every 2–3-letter string, so it labels them all English, Tagalog `di`/`nag`/`naman` included. The gain is an artefact, and v3 keeps the skip (unlabelled tokens are `UNK`). |
| LID limitation and future work | ⬜ | Paper: Limitations states that token LID uses lexicons + general-purpose `langid` (not a Taglish-trained model), with Phase 2's measured error. Future work points to a Taglish-trained token LID model (the authors' earlier work), which is not used here, to keep the scope. See the Phase 0 spec → Detector freeze. |
| Comparison with existing Taglish resources | ⬜ | Size, domain, parallelism and validation vs TweetTaglish (Herrera, Aich & Parde, LREC 2022), PHINC (Srivastava & Singh, W-NUT 2020) and FiReCS. |

## Corrections to earlier figures

* **Estimated detector false negatives:** about 1,267 (95% CI 1,079–1,478), down from about 3,866.
  The old figure applied the unweighted audit prevalence (29.2%) to the whole excluded pool. The
  audit over-sampled the `pure_tl` stratum (215 of 2,102) relative to `pure_en` (216 of 11,106),
  so each stratum's rate must be weighted by its size.
* **Translation-validation κ:** mean 0.57 with 99.7% raw agreement (prevalence paradox). Report raw
  agreement and PABAK/AC1 alongside κ.
* **Google Translate baseline:** 28 rows were actually Llama output (fallback). Scores are reported
  with and without them.
