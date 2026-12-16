# Phase 3 · Parallel + sentiment set

**Status:** draft · **Depends on:** 0, 1, 2 · **Hardware:** Apple GPU (MPS), CUDA or CPU for silver sentiment (run on a MacBook Air M5); Colab/Kaggle T4 for Qwen · **Human time:** about 100–115 h

## Goal

Build the parallel corpus: 5,000 Taglish sentences, each with
- a human-verified English translation
- a human sentiment label, `positive` / `negative` / `neutral` / `mixed` (the label set of
  SentiTaglish, Cosme & De Leon 2024, applied per sentence)

Both are gold: the preservation benchmark compares each system's translation against the English
(meaning) and against the source's sentiment label (sentiment). They are split into a frozen test set
and train/dev sets. This is the paper's second contribution and the data for Tasks 2–4.

**Decided 2026-12-16:**
* Sentiment is annotated as simply as SentiTaglish (one label per sentence): preservation only needs
  the same labels on source and output. The 5-point score, `carrier` and the separate mixed flag
  are dropped, and Qwen does not suggest a sentiment.
* The test set is a 3 × 3 grid, 500 per sentiment class × `mix_bin` thirds, because per-class
  preservation is a main result (at n = 500 a rate is accurate to about ±4 points).
* At least 200 test sentences contain a `MIX` word (a Tagalog affix on an English root), so the
  benchmark can report whether systems handle mixed words. The test stays 1,500 sentences.

## Inputs

* `data/processed/candidate-pool.csv` (Phase 0): detector-Taglish sentences with `sentence_id`,
  `review_id`, `cmi` and `mix_bin`.
* Phase 1 guidelines and Phase 2 items (excluded from this sample).
* The pinned sentiment model `cardiffnlp/twitter-xlm-roberta-base-sentiment` at revision
  `f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8`.

## Outputs

| Path | Content | Hashed / frozen |
|---|---|---|
| `data/interim/silver_sentiment.csv` | `sentence_id`, `silver_label`, `p_neg`, `p_neu`, `p_pos` for all 45,897 | frozen + hashed |
| `02-corpus-construction/03-parallel-set/results/silver_class_counts.csv` | class counts, the review gate | yes |
| `data/processed/parallel_sample.csv` | 5,000 (+ reserve) `sentence_id`s with `intended_split`, test `cell`, `has_mix` and `p_include` | yes |
| `data/raw/annotations/keys/mix_word_check.csv` | every distinct `MIX` word among the test candidates, marked correct / wrong by the author | yes |
| `data/interim/qwen_prefill.jsonl` | Qwen draft translations | frozen + hashed |
| `data/raw/annotations/keys/parallel_controls.csv` | planted flaws and their answers | yes |
| `02-corpus-construction/03-parallel-set/batches/batch_XX/A{n}.xlsx` | annotation sheets | yes |
| `data/raw/annotations/parallel/…` | filled sheets (raw) | yes |
| `corpus/tagenpc/{train,dev,test}.csv` | the released splits | yes |
| `02-corpus-construction/03-parallel-set/results/parallel_agreement.csv`, `corpus_v2_statistics.csv` | agreement, statistics | yes |

**Released columns:**
* `sentence_id`, `review_id`, `taglish`, `english`
* `sentiment` (`positive` / `negative` / `neutral` / `mixed`)
* `translation_source` (accepted or corrected), `cmi`
* `split`

## Scripts & code (`02-corpus-construction/03-parallel-set/`)

* **`silver_sentiment.py` (built 2026-12-16; run once, 1.5 min on MPS):**
  * Run the pinned XLM-R over the 45,897 Taglish sentences with batched inference (sorted by
    length, `max_length` 128, fp32). Labels are read from the model's `id2label`.
  * Probabilities are rounded to 4 decimals and the label is their argmax, so devices that differ
    only in the last digits write the same file (CPU reruns are byte-identical; MPS vs CPU differed
    in one probability by 0.0001 on 200 sentences, with no label change).
  * Refuses to overwrite the frozen output without `--force`; `--limit N` is a smoke test that must
    write outside the frozen paths. The run is recorded by `tagenpc.manifest.record_run`.
  * Write `silver_class_counts.csv` (silver label × `mix_bin` × `has_mix`).
  * **Review gate:** stop and report the counts before running the sampling script.
  * Used only to over-sample negative and neutral test candidates.
* **`parallel_set_sample.py`:** stratified sampling, described under Method.
* **`qwen_prefill.py` (Colab T4):**
  * Qwen drafts with greedy decoding.
  * `tagenpc.checkpointing.JsonlCheckpoint` saves every 50 items and syncs to Drive. **Built in this
    phase** (moved from Phase 0 on 2026-12-16): `JsonlCheckpoint(path, key="sentence_id")` with
    `.done_ids()`, `.append(records, every=50)` (fsync per flush, duplicates skipped on resume) and
    `sync_to(dir)`; a kill-and-resume test leaves no duplicate `sentence_id`.
  * `tagenpc.manifest.record_run(step, models, params)`, merging into `data/run_manifest.json`.
    **Built in this phase**, together with `requirements.txt` (`uv pip compile`, for Colab) and the
    GPU dependency group.
* **`annotation_export.py`:**
  * Plants the controls and builds the batches of 250.
  * Each workbook has an Instructions sheet and `Guide - Taglish`, `Guide - Sentiment` and
    `Guide - Translation` sheets (`tagenpc.workbook.add_guide_sheet`).
  * Asserts that no key column leaks.
* **`merge_annotations_splits.py`:** import, adjudication, splits, release files.

## Method

**Silver labels (selection only).**
* The silver labels are used **only to choose** which sentences to annotate. They never become the
  gold, and annotators never see them.
* They let the test set reach 500 per class: Shopee reviews are mostly positive, and an earlier
  sample of these reviews showed sentiment is preserved less often for negative and neutral
  (42–62%), so per-class preservation is a main result.

**Sample (seed 42).** This is step 6 of the pipeline in `README.md`. Every sampled item gets its
`intended_split` at sampling time, before any drafting or benchmarking, so nothing leaks between
splits.
* **Test (1,500): a 3 × 3 grid** of sentiment (pos / neg / neu) × `mix_bin` (low / mid / high),
  about 167 per cell after annotation.
  * Candidates are drawn per cell by **silver** sentiment, over-sampled about 2× because silver is
    noisy (multipliers re-set from practice data if available). About 2,700 candidates plus a
    reserve tranche held back until needed.
  * Items annotated `mixed` are kept and reported as they come; they don't fill a class quota.
  * A cell that runs short is filled from another `mix_bin` of the same class, and reported.
* **`MIX` minimum: at least 200 test sentences with a `MIX` word.**
  * `has_mix = n_mix > 0` from the pool, known before annotation, so the count is exact.
  * Quota of about 23 per cell (200 / 9): in each cell, `MIX` candidates are drawn first (× the
    over-sample), then the rest of the cell; at final selection, `MIX` items are taken first.
  * Shortfalls (likely negative × high) move to another `mix_bin` of the same class, and are
    reported.
* **Inclusion weights.** Every test item records `p_include` for its (cell, `has_mix`) group, so
  any result can be reweighted to the natural distribution (`MIX` is 5.5% of the Taglish pool).
* **`MIX` word check (author, about 1 h).** `mix_word_check.csv` lists every distinct `MIX` word
  among the test candidates; the author marks each correct or wrong. A sentence whose only `MIX`
  words are wrong loses `has_mix`, and the `MIX` precision is reported. The pool has 365 distinct
  `MIX` words; known suspects are `la-la-la` (song filler, wrong) and `inorder` (Tagalog
  "in-order" vs the English typo "in order"); `cu-cute` and `pang-internet` are valid.
* **Train/dev (3,500):** sampled in proportion to the natural `mix_bin` distribution, so they
  reflect real data.
* **Exclusions:** Phase 1 and Phase 2 items, and `previously_annotated_sentences`.
* **One review, one split:** sample at most one sentence per `review_id` for the test candidates.
  Train/dev keep all of a review's sentences in the same split.

**Qwen prefill.**
* The model is `Qwen/Qwen2.5-7B-Instruct`, or another model pinned at review. Its revision goes in
  the manifest.
* One prompt returns JSON `{translation}`. Temperature 0, greedy decoding.
* No sentiment suggestion is shown on any item: annotators label sentiment blind, so the gold is
  never anchored on a model.
* Qwen is **never** one of the evaluated systems in Tasks 2–4, so drafting cannot favour itself.

**Controls (about 5%).**
* Planted flawed drafts: one meaning-changing word swapped, or one clause dropped.
* The answers go in the key.

**Annotation per item:**
* accept/correct the translation, using the Phase 1 checklist
* one sentiment label: `positive`, `negative`, `neutral` or `mixed`
* the `not_taglish` flag, which removes the item. It covers every Phase 1 non-Taglish label,
  including `other_lang` (any Cebuano or other non-Tagalog Philippine-language word)

**Overlap and adjudication.**
* 15% double-annotated, plus 100% of test items double-annotated for sentiment.
* Two annotators (a third if one joins); the adjudicator resolves disagreements.
* **Translation pilot:** the first 50 drafts are double-annotated before the rest go out. If
  translation-accept κ < 0.6, `translation_checklist.md` is revised (logged in its `CHANGELOG.md`)
  and re-piloted.

**Splits.**
* **Test:** about 167 adjudicated items per cell (500 per class), in a seeded random order,
  taking `has_mix` items first until each cell's quota is met. The final class, bin and `MIX`
  counts are reported.
  * Frozen permanently.
  * Its file hash is quoted in the paper.
* **Dev:** 500.
* **Train:** 3,000. Leftover adjudicated items go to train.

## Human work

* About 6,200 items to annotate (5,000 + test over-sample − exclusions).
* About 60 s per item, covering translation and sentiment: about 105 h.
* `MIX` word check: about 1 h (author).
* About 1,500 test items re-labelled for sentiment (second annotator, blind) at about 10 s each:
  about 4 h.
* Adjudication: about 10 h.
* Batches of 250 let work run in parallel with Phase 4 setup.

## Acceptance criteria

- [ ] The silver class counts were reviewed by the user before sampling.
- [ ] No `review_id` appears in more than one split.
- [ ] Test has 500 items per class, `mix_bin` balanced within each class, and ≥ 200 `has_mix`
  items after the word check. Its SHA-256 is recorded in `checksums.sha256`.
- [ ] Every test item has `p_include`; reweighting with it recovers the pool's class and `MIX`
  proportions.
- [ ] Control catch rate is reported per annotator, and is ≥ 90%.
- [ ] Agreement is reported:
  - Taglish flag: κ
  - sentiment: Cohen's κ (4 labels) and per-label agreement, plus Krippendorff's α
  - translation accept: κ, with raw agreement shown alongside it (the prevalence paradox)
- [ ] The rate of Qwen drafts accepted unchanged is reported. A high rate is a known
  anchoring risk and has to be disclosed.
- [ ] `make reproduce` regenerates the splits byte-identically from the raw annotations.

## Risks & open questions

* **Too few true negatives or neutrals.** If fewer than 500 of either survive verification,
  annotate a reserve tranche. The sampling script draws it up front, held back until needed.
* **Anchoring on Qwen drafts.** Measure it with the planted flaws and the unchanged-acceptance
  rate. Test translations are still Qwen-seeded, so Task 3's reference-based metrics favour
  Qwen-like outputs. Qwen is not evaluated, and reference-free metrics plus human evaluation
  (Phase 5) carry the main results.
* **No product-category stratification.** The raw data has no category column, so the sample
  can't be balanced by product type. The paper reports this as a limitation.
* **Rare cells.** Negative × high-mix × `MIX` may be very small; the shortfall rule covers it.
* **Test set is not the natural distribution** (balanced classes, `MIX` raised to about 13%).
  Report per-class and macro results, reweighted natural-distribution results, and dev results.
* **Mixed is rare at sentence level.** Report it, but make no per-class claims on it if it is small.
