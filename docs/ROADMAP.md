# Roadmap

Open work, known limitations and corrections to earlier figures. **Status:** ✅ done · 🟡 partly done ·
⬜ open. Release tasks are tracked in issue #1.

## Evaluation

| Item | Status | Where / what |
|---|---|---|
| Detector precision, recall and F1 on an annotated set | 🟡 | `05-evaluation/01-detection-reliability`: precision (batch false positives), recall (stratum-weighted false-negative audit), F1, bootstrap CIs. Open: precision comes from a non-random batch. A random sample of *detected* sentences would make it representative. |
| Detector ablation | ✅ | `05-evaluation/04-detector-comparison` → `detector_ablation.csv`. Removing the lexicon or `langid` drops recall to 0.65 / 0.70. The 2–3-letter skip costs recall (0.971 → 0.985 without it). Moving the loanwords `seller`, `order`, `baby`, `rider` and `shopee` from the Tagalog to the English list raises F1 0.920 → 0.947. That fix came from inspecting batch errors, so it needs confirming on fresh gold. |
| Word-level detector (v2, PinoyBot-style) | 🟡 | `02-language-identification`. The provisional model, trained on PinoyBot words only, is **worse** than v1 (ΔF1 −0.014 [−0.024, −0.005]). It tags common English words (`was`, `what`, `again`, `also`) as FIL, because PinoyBot has only 1,900 ENG words. Next: label `docs/annotation/token_lid_blank.csv` (1,988 Shopee tokens), retrain, and re-compare. |
| Human evaluation of meaning and sentiment preservation | ⬜ | Humans rate adequacy (1–5) and sentiment of the source and each system's output on a random subset (e.g. 200 pairs × 3 systems). |
| Fair baseline comparison | 🟡 | `03-benchmark` scores the **uncorrected** Gemma proposal (`mt_proposal`), labels Gemma as the reference source, and leaves the head-to-head to Llama vs Google. Full fix: references written independently of any system. |
| Significance tests between systems | ✅ | Paired bootstrap (BLEU/chrF), Wilcoxon signed-rank (cosine), McNemar (sentiment preservation), Holm-corrected. |
| Class imbalance (neutral / negative sentiment) | 🟡 | Per-class and macro-averaged sentiment preservation in `03-benchmark`. The minority classes stay small. |
| Extrinsic use of the corpus | ✅ | `03-benchmark`: TagEnPC as an MT test set. |

## Documentation

| Item | Status | Where / what |
|---|---|---|
| Source of the Shopee dataset | ⬜ | The reviews came from a provided dataset (no collection stage). `DATASHEET.md` → Collection: name the provider and their collection procedure. |
| Permission and terms of use | ⬜ | `DATASHEET.md` → Permission. |
| Release venue and data licence | ⬜ | `DATASHEET.md` → Distribution. |
| Lexicon source and size | 🟡 | `DATASHEET.md` explains that non-lexicon words are not removed. Their source still needs confirming. |
| Justification for the Tier 3 short-string cutoff | 🟡 | The ablation does not support the cutoff: sending 2–3-letter tokens to `langid` raises recall with no precision loss (F1 0.920 → 0.925). Either drop the cutoff in a future version or justify it another way. |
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
