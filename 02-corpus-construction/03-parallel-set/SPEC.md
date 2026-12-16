# Phase 3 · Parallel + sentiment set

**Status:** draft · **Depends on:** 0, 1, 2 · **Hardware:** 3050 + Colab T4 · **Human time:** about 95–105 h

## Goal

Build the parallel corpus: 5,000 Taglish sentences, each with
- a human-verified English translation (the main contribution)
- a human sentiment label, `positive` / `negative` / `neutral` / `mixed` (a bonus layer, using the
  label set of SentiTaglish, Cosme & De Leon 2024, applied per sentence)

They are split into a fixed test set, balanced by mixing level, and train/dev sets. With the Phase 0
Taglish corpus, this set is the paper's contribution, and it is the data for Tasks 2–4.

**Decided 2026-12-16:** sentiment is a bonus layer, annotated as simply as SentiTaglish (one label
per sentence). The 5-point score, `carrier` and the separate mixed flag are dropped, and Qwen no
longer suggests a sentiment. The test set is balanced by mixing level, not by sentiment, with a
minimum of 150 negative and 150 neutral sentences.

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

* **`silver_sentiment.py` (3050):**
  * Run the pinned XLM-R over the pool with batched inference.
  * Write `silver_class_counts.csv`.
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
* They guarantee enough negative and neutral sentences in the test set: Shopee reviews are mostly
  positive, and an earlier sample of these reviews showed sentiment is preserved less often for
  negative and neutral (42–62%), so per-class results need enough of both.

**Sample (seed 42).** This is step 6 of the pipeline in `README.md`. Every sampled item gets its
`intended_split` at sampling time, before any drafting or benchmarking, so nothing leaks between
splits.
* **Test (1,500): balanced by mixing level.** 500 per `mix_bin` (low / mid / high), so Phase 6 can
  report results by how mixed a sentence is. If `high` runs short, the shortfall is filled from
  `mid` and reported.
  * **Sentiment floor:** at least 150 gold `negative` and 150 gold `neutral` in test. Within each bin,
    silver-negative and silver-neutral candidates are over-sampled (about 2×, since silver is noisy)
    so the floor survives annotation; the rest of each bin follows the natural distribution.
  * Candidates: about 1,900 (1,500 + the over-sample + a reserve tranche held back until needed).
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
* **Test:** 500 adjudicated items per `mix_bin`, in a seeded random order, taking negative and
  neutral items first until each reaches 150. The final sentiment and bin counts are reported.
  * Frozen permanently.
  * Its file hash is quoted in the paper.
* **Dev:** 500.
* **Train:** 3,000. Leftover adjudicated items go to train.

## Human work

* About 5,600 items to annotate (5,000 + test over-sample − exclusions).
* About 60 s per item, covering translation and sentiment: about 95 h.
* About 1,500 test items re-labelled for sentiment (second annotator, blind) at about 10 s each:
  about 4 h.
* Adjudication: about 10 h.
* Batches of 250 let work run in parallel with Phase 4 setup.

## Acceptance criteria

- [ ] The silver class counts were reviewed by the user before sampling.
- [ ] No `review_id` appears in more than one split.
- [ ] Test has 500 items per `mix_bin` and at least 150 `negative` and 150 `neutral`. Its SHA-256 is
  recorded in `checksums.sha256`.
- [ ] Control catch rate is reported per annotator, and is ≥ 90%.
- [ ] Agreement is reported:
  - Taglish flag: κ
  - sentiment: Cohen's κ (4 labels) and per-label agreement, plus Krippendorff's α
  - translation accept: κ, with raw agreement shown alongside it (the prevalence paradox)
- [ ] The rate of Qwen drafts accepted unchanged is reported. A high rate is a known
  anchoring risk and has to be disclosed.
- [ ] `make reproduce` regenerates the splits byte-identically from the raw annotations.

## Risks & open questions

* **Too few true negatives or neutrals.** If fewer than 150 of either survive verification,
  annotate a reserve tranche. The sampling script draws it up front, held back until needed.
* **Anchoring on Qwen drafts.** Measure it with the planted flaws and the unchanged-acceptance
  rate. Test translations are still Qwen-seeded, so Task 3's reference-based metrics favour
  Qwen-like outputs. Qwen is not evaluated, and reference-free metrics plus human evaluation
  (Phase 5) carry the main results.
* **No product-category stratification.** The raw data has no category column, so the sample
  can't be balanced by product type. The paper reports this as a limitation.
* **Test set is not the natural sentiment distribution** (negative and neutral are raised to 150).
  Report per-class and macro F1, and the natural-distribution dev results alongside it.
* **Mixed is rare at sentence level.** Report it, but make no per-class claims on it if it is small.
