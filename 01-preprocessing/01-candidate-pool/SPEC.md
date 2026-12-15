# Phase 0 · Candidate pool

**Status:** built (2026-12-16) · **Depends on:** none ·
**Hardware:** local CPU · **Human time:** none ·
**Stage folder:** `01-preprocessing/01-candidate-pool/`

## Goal

Build the candidate pool, which is steps 1–4 of the pipeline in `PLAN.md`:
- cleaning, including near-duplicates
- detector v3 (token labels `TL`, `EN`, `MIX`, `NE`, `UNIV`, `UNK`)
- the mixing description (CMI, switch points, mix bins, dominant language)

**Scope decided 2026-12-16.** This phase is preprocessing only. The shared tooling that only
later phases use moved to the phase that first needs it:
- `checkpointing.py`, `manifest.py` and `requirements.txt` → Phase 3, for the Qwen drafts
- the GPU and evaluation dependencies → Phases 3, 4 and 6
- calamanCy → Phase 7 (Task 1 baseline)

**Done before this phase, by the repository reorganization:**
- v1 is frozen at tag `ailric-2026`.
- `clean_text` and the v1 sentence split and filter are in `tagenpc/preprocessing.py`. They were
  checked to reproduce v1's 62,366-sentence pool exactly.

## Inputs

* `data/raw/shopee_reviews.xlsx`.
* `tagenpc/preprocessing.py`, `detector.py` (the v1/v2 tagger), `gold.py` (AILRIC 2026 gold in
  `data/raw/annotations/v1/`) and `evaluation.py`.
* `data/external/v1-reference/stratum_sizes.csv`: v1 pool sizes by v1 label. They weight the
  indicative precision on the AILRIC 2026 gold.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `data/processed/candidate-pool.csv` | one row per sentence: `sentence_id`, `review_id`, `sentence`, `v3_label`, `n_tl` … `n_unk`, `cmi`, `switch_points`, `mix_bin` (Taglish only), `dominant_lang` | yes |
| `results/pipeline_flow.csv` | step, unit, items in, removed and out, reason (the paper's flow table) | yes |
| `results/inclusion_sensitivity.csv` | Taglish counts and indicative P/R/F1 at k = 1, 2, 3 and under the ≥ 20%-each ratio rule | yes |
| `results/mix_distribution.csv` | `mix_bin` × `dominant_lang` counts | yes |
| `figures/cmi_distribution.png` | CMI histogram with the 20/40 cut points | no |
| `tagenpc/detector.py` | `tag_tokens_v3`, `detect_v3`, `label_counts`, `label_from_counts` | n/a |
| `tagenpc/cmi.py` | `cmi`, `switch_points`, `mix_bin`, `dominant_lang` | n/a |
| `tagenpc/preprocessing.py` | `clean_reviews_v3`, `filter_length`, `drop_exact_duplicates`, `near_duplicate_key`, `lid_text` | n/a |
| `tagenpc/tests/` | unit tests for detector v3, CMI and cleaning (`make test`) | n/a |

## Notebook & code

**`01-candidate-pool.ipynb`.** Its sections follow steps 1–4 and it logs every removal to
`pipeline_flow.csv`.

**Cleaning** reuses `tagenpc.preprocessing`, in this order:
1. `clean_reviews_v3` (v1's cleaning plus the missed template labels)
2. `split_sentences`
3. `filter_length` (5–25 words)
4. `drop_exact_duplicates`
5. near-duplicates, by `near_duplicate_key` (lowercase, letters and spaces only)

* **Template labels.** v1 already strips `Product quality:`, because its pattern matches any label
  ending in a field name. The ones it misses are `Design:` (7 reviews) and `Pack:`. Both appear only
  at the start of a line, so they are matched only there, and "…mamili ng design:/" inside a
  sentence is kept.
* **LID copy** (`lid_text`). A lowercased copy with URLs, prices (`₱199`, `199php`) and numbers with
  units (`3pcs`, `10:30`) replaced by `<m>`. The original text is kept for translation.
* **IDs.** `sentence_id = s-00000…` in pool order, and `review_id = r-00000…` in order of first
  appearance. These are new numbers, not shared with v1's `sent_index`.

**Detector v3** (`tagenpc/detector.py`). `tag_tokens_v3` reads the LID copy and labels each token,
earliest rule first:
1. **`UNIV`:** the mask and numbers.
2. **`NE`:** a token on `BRANDS`, a reviewed list of couriers, e-wallets, platforms and brands.
   * **Why a list, not calamanCy NER:** decided 2026-12-16. Brands are rarely capitalized in these
     reviews, and calamanCy's NER is trained on news.
   * **Left out:** `shopee` stays an English loanword, and ambiguous words (`dito`, `smart`, `sun`,
     `flash`, `maya`) are not brands.
3. **`MIX`:** a Tagalog affix on an English root. Reduplication is handled (`nag-oorder`,
   `nagsesend`).
   * **Hyphenated** (`nag-order`, `i-ship`, `o-order`, `napicture-an`): the root must pass the
     English check. That is `MIX_ROOTS`, the v3 English lexicon, or `langid`, and `langid` only for
     roots of 5+ letters, because it calls `aral` English.
   * **Run together** (`nagdeliver`, `natry`): only roots in `MIX_ROOTS`, a list of verbs. A Tagalog
     lexicon word is never `MIX`, so `mahal` and `pagod` can't be.
   * `ilove` and `ilike` are English, so `love` and `like` are not on the list.
   * A Tagalog affix on a non-English root (`mag-aral`) is `TL`. An English prefix (`pre-order`,
     `non-cod`) is `EN`.
4. **`TL` / `EN`:** the v2 tiers. The lexicons add `item`, `sale` and a few frequent texting forms
   (`ok`, `nmn`, `lng`).
5. **`UNK`:** every token no rule labelled. 77.5% of them are 2–3-letter Tagalog and English words
   (`to`, `in`, `di`, `nag`) that the tiers skip.
   * **Why the short-word skip stays:** `langid` returns the same score for every 2–3-letter string,
     so sending them to it would label them all English.
   * `UNK`, `NE` and `UNIV` count toward neither language.

**No other-language label** (decided 2026-12-16). The corpus is Tagalog–English only, and the
detector knows only those two languages. An earlier draft had an `OTH` label for a Cebuano word list
and an `oth_max` cutoff chosen by human review. It was removed: it matched only 168 tokens, and
Cebuano sentences that look Taglish are rejected anyway by the human `not_taglish` judgements in
Phases 2–3, which are final. Their words get `TL`, `EN` or `UNK` like any other token.

**`detect_v3(lid, k=1)`** labels the whole sentence:
* `n_tl = TL + MIX` and `n_en = EN + MIX`.
* `taglish` when `min(n_tl, n_en) ≥ k`.
* Otherwise the language with more tokens (`pure_tl` or `pure_en`), or `undetermined`.

`detect_v2` and `tag_tokens_v1` are unchanged, for the ablations.

**`tagenpc/cmi.py`:**
* `cmi` is the code-mixing index of Das & Gambäck (2014), rounded to 6 decimals so exact shares land
  on the bin edges.
* `switch_points` counts the TL↔EN changes, plus one for each `MIX` token.
* `mix_bin` uses fixed cut points: `low` below 20, `mid` from 20 to 40, `high` at 40 or more.
* `dominant_lang` is `tl`, `en` or `tie`.

## Results (2026-12-16)

71,978 raw reviews become 45,897 Taglish sentences:

| Step | Count |
|---|---|
| raw reviews | 71,978 |
| clean reviews | 56,026 |
| sentences | 102,288 |
| 5–25 words | 63,757 |
| unique | 62,365 |
| after near-duplicates (887 removed) | **61,478** |
| Taglish at k = 1 | **45,897** (74.7%) |

* **Labels:** Taglish 45,897 · English only 14,442 · Tagalog only 1,127 · undetermined 12.
* **Tokens:** EN 49.8% · TL 38.3% · UNK 10.2% · UNIV 1.3% · MIX 2,705 tokens · NE 299.

| Rule | Taglish | P | R | F1 (indicative, AILRIC 2026 gold) |
|---|---|---|---|---|
| k = 1 | 45,897 | 0.919 | 0.982 | **0.949** |
| k = 2 | 37,087 | 0.956 | 0.835 | 0.892 |
| k = 3 | 26,569 | 0.980 | 0.606 | 0.749 |
| each language ≥ 20% | 39,114 | 0.946 | 0.869 | 0.906 |

* **Mix bins:** low 15.5% · mid 47.5% · high 37.0%. The median CMI is 33.3, and the median number
  of switch points is 3.

## Detector freeze (decided 2026-12-16)

Detector v3 is frozen as built, and Phase 2 measures it as it is.
* **No lexicon patch for `langid` errors.** Some Tagalog words come out English (`bagay`, `medyo`,
  `tela`, `bilis`). Adding them to the Tagalog lexicon was considered and rejected. The words were
  noticed in this pool, so patching them would tune the detector on the data it is tested on.
* **Any change after Phase 2 samples** would invalidate its precision and recall. A change would
  mean re-sampling and re-annotating.
* **For the paper:**
  * **Limitations:** token LID uses lexicons and a general-purpose identifier (`langid.py`,
    restricted to `tl`/`en`), not a model trained on code-switched Taglish. The resulting false
    positives are measured in Phase 2 and removed by the human `not_taglish` check.
  * **Future work:** replace it with a token-level LID model trained on code-switched Taglish
    (e.g. the authors' earlier work). That model is deliberately not used here, to keep the paper's
    scope to the corpus.

## Acceptance criteria

- [x] Tag `ailric-2026` exists and points to the last v1 commit (`1f6e5a9`).
- [x] `make reproduce` runs the notebook, the unit tests and `make verify`.
- [x] Two runs give byte-identical `candidate-pool.csv` and result tables.
- [x] `sentence_id` is unique, and each `review_id` maps to one source review (asserted in the
  notebook).
- [x] `pipeline_flow.csv` accounts for every item. In − removed = out on every row where the unit
  doesn't change (asserted).
- [x] `tag_tokens_v3` and `detect_v3` pass the unit checks in `tagenpc/tests/test_detector_v3.py`,
  with at least one per label. They include `Nag-order` → `MIX`, 'Ang ganda ng quality' →
  `taglish` at k = 1, `j&t`/`gcash` → `NE`, '3pcs ₱199' → `UNIV`, and `mahal`/`pagod` never
  `MIX`.
- [x] `inclusion_sensitivity.csv` reports k = 1, 2, 3 and the ratio rule. k = 1 gives 45,897,
  against 45,890 on v2 tags.
- [x] `cmi` passes its unit checks: all-Tagalog → 0, 1 of 4 → 25, even split → 50, 1 of 5 → 20,
  which is `mid`.
- [x] `01-candidate-pool.ipynb` meets the notebook documentation rule in `PLAN.md`.

## Risks & open questions

* **Inherited tier errors.** v3 reuses the v2 tiers, so `langid` errors remain. Examples are
  `payment` → `TL` and `bilis` → `EN`. Long English words often come out `UNK`, because v1's raw
  score cutoff (> −2) rejects them. Phase 2 measures these errors on random gold.
* **`MIX` coverage.** Some hyphenated forms miss when `langid` doesn't call the root English
  (`naka-bubble` → `TL`).
* **Other Philippine languages are not filtered.** Cebuano sentences with English words can pass
  as Taglish. Phases 2–3 reject them through `not_taglish`, and Phase 2's error breakdown reports
  how many there were.
* **The pool changed.** The pool has 61,478 sentences (v1: 62,366). Phase 2's stratum sizes are
  computed from `candidate-pool.csv`.
* **Mix bins.** `low` is the smallest bin, not the largest the spec expected, at 7,129 Taglish
  sentences. That is still far more than Phase 3's test set needs.
