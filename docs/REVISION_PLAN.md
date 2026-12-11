# Revision Plan: PCJ Submission 38

Response tracker for the Philippine Computing Journal reviews (Vol. 21 Issue 2; R1 weak reject, R2
strong reject). **Status:** ✅ done in this repo · 🟡 partly done or needs writing · ⬜ open.

## Reviewer 1: experimental rigour

| Comment | Status | Where / what |
|---|---|---|
| P/R/F1 of language identification against a representative annotated set | 🟡 | `04-evaluation/01-detection-reliability`: precision (batch FPs), recall from the stratum-weighted FN audit, F1, bootstrap CIs. Still open: precision comes from a non-random batch. A small random sample of *detected* sentences would make the evaluation fully representative. |
| Independent human evaluation of semantic and sentiment preservation | ⬜ | Plan: humans rate adequacy (1–5) and sentiment of the source and of each system's output on a random subset (e.g. 200 pairs × 3 systems). |
| Fair baselines: Gemma was human-corrected, the others were not | 🟡 | `03-benchmark` compares the **uncorrected** Gemma proposal (`mt_proposal`), labels Gemma as the reference source, and leaves the head-to-head to Llama vs Google. A proper fix needs references written independently of any system. |
| Significance tests between methods | ✅ | Paired bootstrap (BLEU/chrF), Wilcoxon signed-rank (cosine), McNemar (sentiment preservation), Holm-corrected. |
| Ablation of pipeline components | ⬜ | Re-run the detector on the audit sample + batch with lexicon / morphology / `langid` tiers turned off one at a time. |
| Sampling procedure and class imbalance (neutral/negative) | 🟡 | Sampling documented (`PROVENANCE.md`, `DATASHEET.md`). Per-class and macro-averaged sentiment preservation in `03-benchmark`. The paper still needs to discuss this. |
| Differentiate from existing Taglish datasets and translation frameworks | ⬜ | Writing: compare with TweetTaglish, FiReCS and PHINC on size, domain, parallelism and validation. |

## Reviewer 2: motivation, citations, methods detail

| Comment | Status | Where / what |
|---|---|---|
| Establish need for the parallel corpus / gap in cross-lingual analysis | ⬜ | Writing. Cite Gowda et al. (2022), Srivastava & Singh (2020), Herrera, Aich & Parde (2022). |
| Tone down "Philippine digital economy speaks Taglish" | ⬜ | Writing. |
| Cite the uncited claims (models struggle with Taglish; localized classifiers) | ⬜ | Writing. |
| How were reviews collected, and with what criteria? | ⬜ | Reviews came from a provided dataset (no collection stage). `DATASHEET.md` → Collection: TODO name the provider and their collection procedure. |
| Permission to collect the reviews? | ⬜ | `DATASHEET.md` → Permission (TODO). |
| Tier 1: are non-lexicon words removed? Lexicon size and source? | 🟡 | Answered in `DATASHEET.md` (not removed; they fall through to later tiers). Source still TODO. |
| Tier 3: cite support for the length cutoff | ⬜ | Find a citation for character-n-gram LID being unreliable on very short strings, or back the cutoff with the ablation. |
| Extrinsic evaluation of the dataset | ✅ | `03-benchmark`: TagEnPC as an MT test set. |
| Will it be public? | ⬜ | `DATASHEET.md` → Distribution (TODO: venue + data licence). |
| Fix TweetTaglish citation (Herrera, Aich & Parde, LREC 2022, pp. 2090–2097) | ⬜ | Writing. Check every other reference too. |
| Add PHINC (Srivastava & Singh, W-NUT 2020, pp. 41–49) | ⬜ | Writing. |

## Numbers that change in the revised paper

* **Estimated detector false negatives:** about 1,267 (95% CI 1,079–1,478), down from about 3,866.
  The old figure applied the unweighted audit prevalence (29.2%) to the whole excluded pool. The
  audit over-sampled the `pure_tl` stratum (215 of 2,102) relative to `pure_en` (216 of 11,106),
  so each stratum's rate must be weighted by its size.
* **Translation-validation κ:** mean 0.57 with 99.7% raw agreement (prevalence paradox). Report raw
  agreement and PABAK/AC1 alongside κ.
* **Google Translate baseline:** 28 rows were actually Llama output (fallback). Report scores with
  and without them.
