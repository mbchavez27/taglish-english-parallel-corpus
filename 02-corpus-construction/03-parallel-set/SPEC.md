# Phase 3 · Parallel + sentiment set

**Status:** draft · **Depends on:** 0, 1, 2 · **Hardware:** 3050 + Colab T4 · **Human time:** 100–120 h

## Goal

Build the core resource: 5,000 Taglish sentences, each with
- a human-verified English translation
- a human 5-point sentiment label
- the language carrying the sentiment
- a mixed flag

They are split into a fixed, class-balanced test set and train/dev sets. This set is the paper's
main contribution, and it is the data for Tasks 2–4.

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
| `data/processed/parallel_sample.csv` | 5,000 (+ reserve) `sentence_id`s with `intended_split` | yes |
| `data/interim/qwen_prefill.jsonl` | Qwen draft translation + sentiment suggestion | frozen + hashed |
| `data/raw/annotations/keys/parallel_controls.csv` | planted flaws and their answers | yes |
| `02-corpus-construction/03-parallel-set/batches/batch_XX/A{n}.xlsx` | annotation sheets | yes |
| `data/raw/annotations/parallel/…` | filled sheets (raw) | yes |
| `corpus/tagenpc/{train,dev,test}.csv` | the released splits | yes |
| `02-corpus-construction/03-parallel-set/results/parallel_agreement.csv`, `corpus_v2_statistics.csv` | agreement, statistics | yes |

**Released columns:**
* `sentence_id`, `review_id`, `taglish`, `english`
* `sentiment_5`, `polarity`, `carrier`, `mixed`
* `translation_source` (accepted or corrected), `cmi`
* `split`

## Scripts & code (`02-corpus-construction/03-parallel-set/`)

* **`silver_sentiment.py` (3050):**
  * Run the pinned XLM-R over the pool with batched inference.
  * Write `silver_class_counts.csv`.
  * **Review gate:** stop and report the counts before running the sampling script.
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

**Silver labels and the stratification check.**
* The silver labels are used **only to choose** which sentences to annotate. They never become the
  gold.
* The test set needs 500 human-verified items per polarity. Silver labels are noisy (an earlier
  sample of these reviews showed 42–62% preservation on negative and neutral), so candidates are over-sampled.

**Sample (seed 42).** This is step 6 of the pipeline in `README.md`. Every sampled item gets its
`intended_split` at sampling time, before any drafting or benchmarking, so nothing leaks between
splits.
* **Test candidates:** about 2× per class. That is 1,000 silver-negative, 1,000 silver-neutral
  and 700 silver-positive.
  * Within each polarity, candidates are stratified by `mix_bin`: equal low/mid/high thirds where
    the pool allows, otherwise the shortfall is filled from the neighbouring bin and reported. The bins
    use fixed CMI cut points (20/40), so `high` is the one most likely to run short.
    This keeps the test set from being mostly low-mix sentences, and it lets Phase 6 report
    results by mixing level.
  * Each class gets a different multiplier because silver precision differs by class.
  * The multipliers are re-set from Phase 1 practice data if it is available.
* **Train/dev:** 3,500 sentences sampled in proportion to the natural silver and `mix_bin`
  distribution, so they reflect real data.
* **Exclusions:** Phase 1 and Phase 2 items, and `previously_annotated_sentences`.
* **One review, one split:** sample at most one sentence per `review_id` for the test candidates.
  Train/dev keep all of a review's sentences in the same split.

**Qwen prefill.**
* The model is `Qwen/Qwen2.5-7B-Instruct`, or another model pinned at review. Its revision goes in
  the manifest.
* One prompt returns JSON `{translation, sentiment_5}`. Temperature 0, greedy decoding.
* **Train/dev items** show the Qwen sentiment suggestion.
* **Test items do not:** annotators label test sentiment blind, so test gold is not anchored on
  a model.
* Qwen is **never** one of the evaluated systems in Tasks 2–4, so drafting cannot favour itself.

**Controls (about 5%).**
* Planted flawed drafts: one meaning-changing word swapped, or one clause dropped.
* Wrong sentiment suggestions, train/dev only: the polarity is flipped.
* The answers go in the key.

**Annotation per item:**
* accept/correct the translation, using the Phase 1 checklist
* `sentiment_5`, `carrier`, `mixed`
* the `not_taglish` flag, which removes the item. It covers every Phase 1 non-Taglish label,
  including `other_lang` (any Cebuano or other non-Tagalog Philippine-language word)

**Overlap and adjudication.**
* 15% double-annotated, plus 100% of test items double-annotated for sentiment.
* Two annotators (a third if one joins); the adjudicator resolves disagreements.
* **Translation pilot:** the first 50 drafts are double-annotated before the rest go out. If
  translation-accept κ < 0.6, `translation_checklist.md` is revised (logged in its `CHANGELOG.md`)
  and re-piloted.

**Splits.**
* **Test:** the first 500 adjudicated items per polarity, in a seeded random order. Polarity is
  collapsed from 5 points (1–2 negative / 3 neutral / 4–5 positive).
  * Items are taken round-robin across `mix_bin` within each polarity, so the low/mid/high balance
    survives adjudication. The final bin counts are reported.
  * Frozen permanently.
  * Its file hash is quoted in the paper.
* **Dev:** 500.
* **Train:** 3,000. Leftover adjudicated items go to train.

## Human work

* About 5,600 items to annotate (5,000 + test over-sample − exclusions).
* About 60 s per item, covering translation and sentiment: about 95 h.
* About 1,500 test items re-labelled for sentiment (second annotator, blind) at about 15 s each:
  about 6 h.
* Adjudication: about 10 h.
* Batches of 250 let work run in parallel with Phase 4 setup.

## Acceptance criteria

- [ ] The silver class counts were reviewed by the user before sampling.
- [ ] No `review_id` appears in more than one split.
- [ ] Test has exactly 500 items per polarity. Its SHA-256 is recorded in `checksums.sha256`.
- [ ] Control catch rate is reported per annotator, and is ≥ 90%.
- [ ] Agreement is reported:
  - Taglish flag: κ
  - sentiment: 5-point weighted κ and 3-way κ, plus Krippendorff's α
  - translation accept: κ, with raw agreement shown alongside it (the prevalence paradox)
- [ ] The rate of Qwen drafts accepted unchanged is reported. A high rate is a known
  anchoring risk and has to be disclosed.
- [ ] `make reproduce` regenerates the splits byte-identically from the raw annotations.

## Risks & open questions

* **Too few true negatives.** If fewer than 500 survive verification after the 2× candidates,
  annotate a reserve tranche. The sampling script draws it up front, held back until needed.
* **Anchoring on Qwen drafts.** Measure it with the planted flaws and the unchanged-acceptance
  rate. Test translations are still Qwen-seeded, so Task 3's reference-based metrics favour
  Qwen-like outputs. Qwen is not evaluated, and reference-free metrics plus human evaluation
  (Phase 5) carry the main results.
* **No product-category stratification.** The raw data has no category column, so the sample
  can't be balanced by product type. The paper reports this as a limitation.
* **Balanced test set.** A balanced test set is not the natural distribution. Report macro F1, and
  report the natural-distribution dev results alongside it.
