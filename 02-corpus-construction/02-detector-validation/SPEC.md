# Phase 2 · Detector validation

**Status:** built (2026-12-17); waiting on the controls, then the annotations · **Depends on:** 0, 1 (runs in parallel with the practice round) · **Hardware:** local (3050) · **Human time:** 15–20 h

## Goal

Measure the frozen detector's precision and recall on a **random** sample of the candidate pool,
with CIs. This is step 5 of the pipeline in `PLAN.md`. The detector's rules were tuned by reading
the pool, so the paper needs this independent check. The same gold is also the test set for Task 1
(Phase 7).

## Inputs

* `data/processed/candidate-pool.csv` (Phase 0): `detector_label`, `sentence_id`, `review_id`, `mix_bin`.
* `02-corpus-construction/01-annotation-guidelines/taglish_definition.md` (Phase 1).
* `data/raw/annotations/keys/practice_key.csv`, for exclusions.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `data/raw/annotations/keys/detector_controls.csv` | control candidates; `control_answer` filled by a non-annotator | yes |
| `data/raw/annotations/keys/detector_validation_key.csv` | `item_id`, `sentence_id`, `detector_label`, `stratum`, `is_control`, `control_answer`, `overlap`, `annotators` | yes |
| `02-corpus-construction/02-detector-validation/batches/A{1,2}.xlsx` (A3 if a third annotator joins) | an Instructions sheet, a `Guide - Taglish` sheet (`tagenpc.workbook.add_guide_sheet`), and blind sheets: `item_id`, `sentence`, `label` (one of the Phase 1 labels: `taglish`, `pure_en`, `pure_tl`, `other_lang`, `unclear`), `notes` | no (xlsx embeds timestamps) |
| `data/raw/annotations/detector_validation/A*.xlsx` | filled sheets (raw) | yes |
| `data/raw/annotations/detector_validation/adjudication.csv` | the adjudicator's label for each disagreement | yes |
| `data/interim/detector_baseline_tokens.csv` | GlotLID / `lid.176` label per token of the sampled sentences (`baselines.py`) | yes |
| `data/processed/detector_gold.csv` | adjudicated gold per item | yes |
| `02-corpus-construction/02-detector-validation/results/detector_validation.csv` | precision / recall / F1 with CIs, per-stratum rates | yes |
| `02-corpus-construction/02-detector-validation/results/detector_strata.csv` | Taglish rate per stratum with Wilson CIs | yes |
| `02-corpus-construction/02-detector-validation/results/detector_agreement.csv`, `detector_controls.csv`, `detector_minutes.csv` | κ / raw / PABAK / α on the overlap; control catch rate; seconds per label | agreement and controls |
| `02-corpus-construction/02-detector-validation/results/detector_ablation.csv`, `detector_baselines.csv` | each variant and baseline vs the full detector (paired) | yes |
| `02-corpus-construction/02-detector-validation/results/detector_errors.csv`, `detector_error_counts.csv` | every FP / FN with tokens and a suggested type; counts by type | no (lists sentences; types are hand-completed) |

## Scripts & code

* **`02-corpus-construction/02-detector-validation/sample.py`:** draws the sample,
  adds the controls and overlap, writes the key and the blind sheets, and asserts the key never
  leaks.
* **`02-corpus-construction/02-detector-validation/evaluate.py`:** `adjudicate` (agreement, control
  catch rates, the adjudication sheet), then `score` (gold, metrics, errors, ablation and baselines).
* **`02-corpus-construction/02-detector-validation/baselines.py`:** GlotLID and fastText `lid.176`
  token labels, frozen in `data/interim/`. Optional dependency group `baselines`.
* **Reused code:**
  * `tagenpc.evaluation.stratified_prf` and `paired_difference`
  * `tagenpc.detector.tag_tokens` (its `use_lexicon`, `use_affixes`, `use_langid` and
    `min_langid_len` switches give the ablation variants), `label_counts`, `label_from_counts`

## Method

**Sample.** Seed 42, simple random sampling within each stratum. The strata are detector labels. The
pool sizes below are from `candidate-pool.csv` (Phase 0). The sample sizes are for planning: the
sampling script re-runs the Neyman allocation on these sizes, keeping the total at about 1,500.

| Stratum | Pool size | Sampled | Why |
|---|---|---|---|
| `taglish` (accepted) | 45,897 | 900 | precision |
| `pure_en` | 14,442 | 395 | recall; Neyman allocation |
| `pure_tl` | 1,127 | 190 | recall; Neyman allocation |
| `undetermined` | 12 | 12 | census |

* **Rejected strata use Neyman allocation** (n_h ∝ N_h · S_h). An earlier audit of these
  reviews found about 1% of `pure_en` and 55% of `pure_tl` sentences were really Taglish, so most of the uncertainty in the
  false-negative count sits in `pure_tl`.
* Proportional allocation would give `pure_tl` only about 50 items. The stratified estimator
  re-weights by pool size, so oversampling `pure_tl` adds no bias.
* **Only the 50 Phase 1 practice sentences are excluded**: the same annotators label and discuss
  them, so their labels are not independent.
* **Sentences from earlier annotation rounds stay in** (decided 2026-12-17; the one exception to
  `previously_annotated_sentences`). The estimate must hold for the whole pool, so every sentence
  must be drawable, and those rounds were not random (2,441 `taglish`, 359 `pure_en`, 108 `pure_tl`
  and 11 of the 12 `undetermined` sentences). Annotators re-judge them blind, and the earlier
  labels are not used. Phase 7 notes that part of this gold also appears in the earlier release.
* **Allocation** (`sample.py`): `taglish` 900, `pure_en` ≈ 423, `pure_tl` ≈ 165, `undetermined`
  12 (census); the run summary prints the realised numbers.

**Known-answer controls.**
* 8% of items (about 120).
* They are pool sentences outside the sample whose answer is unambiguous (clearly Taglish, clearly
  English only, clearly Tagalog only). `sample.py controls` lists 240 candidates by rule (several
  tokens of each language, or none of the other, no `UNK`). Someone who is not an annotator (the
  adjudicator) fills `control_answer` for those they are certain of, and export takes the first
  120. Controls are split evenly across annotators.
* The answer lives only in the key.

**Overlap.**
* 15% of non-control items go to every annotator (two, or three if a third joins).
* The rest are split evenly across annotators.

**Labels.** The Phase 1 Taglish labels. Only `taglish` counts as Taglish; `other_lang` (any Cebuano
or other non-Tagalog Philippine-language word) and `unclear` count as not Taglish and are removed.

**Adjudication.**
* On overlap items, agreement wins and the adjudicator decides disagreements (with two annotators,
  every disagreement goes to the adjudicator).
* Single-annotated items take that annotator's label.

**Metrics.**
* `stratified_prf` with strata = detector labels and stratum sizes from the pool, using 10,000
  bootstrap resamples.
* Report:
  * per-stratum Taglish rates
  * agreement on the overlap items (Cohen's κ pairwise, Krippendorff's α)
  * the control catch rate per annotator

**Error breakdown.** Every false positive and false negative is tagged with one of:
* loanword
* named entity
* short token
* langid error
* lexicon gap
* spelling variant
* other language (e.g. Cebuano): the detector does not detect other languages, so this counts the
  sentences annotators labelled `other_lang`
* other

**After the practice round** (decided 2026-12-17: Phase 2 does not wait for it).
* If `taglish_definition.md` is revised, log it in `CHANGELOG.md` and re-export any batch not yet
  labelled. The sample is the same; only the guide sheet changes.
* Items already labelled that the revision could change go back to their annotators for a re-check.
  The whole batch is not redone.
* The practice round's measured seconds per label replace the estimate under Human work.

**Ablation.** Each component of the detector, measured on the gold with `paired_difference`
against the full detector:
* without the lexicon tier, the affix tier, or `langid`
* without the `MIX` or `NE` labels (this phase adds `use_mix` / `use_ne` switches to `tag_tokens`;
  the defaults keep the frozen behaviour)
* with and without the 2–3-letter `langid` skip (`min_langid_len` 4 vs 2)
* at k = 1, 2 and 3 and under the ≥ 20%-each ratio rule: the threshold sensitivity

**Baselines.**
* GlotLID and fastText `lid.176` at token level, with the same "≥ 1 FIL and ≥ 1 ENG" rule.
* calamanCy is reported in Phase 7 (Task 1).

## Human work

* 1,500 items + 120 controls + overlap (15% of 1,500 labelled by the second annotator ≈ 225 extra) ≈ 1,850
  labels across two annotators.
* At about 25 s per label (to be replaced by the practice round's measured time), that is about 13 h.
* Plus about 2 h of adjudication.

## Acceptance criteria

- [ ] The export script asserts that no key column (`detector_label`, `stratum`, `is_control`,
  `control_answer`) appears in any sheet. Items are shuffled, so nothing can be inferred from
  their order.
- [ ] Control catch rate ≥ 90% per annotator. Otherwise that annotator's batch is reviewed.
- [ ] Precision, recall and F1 are reported with 95% CIs.
- [ ] Two runs of the evaluation script give the same hash.
- [ ] Every ablation variant is reported as a paired difference from the full detector, with a CI.
- [ ] Precision and recall at k = 1, 2 and 3 and under the ratio rule are reported, which justifies k = 1.

## Risks & open questions

* **Precision below about 0.90** would raise the cost of Phase 3. The k = 2 row of the ablation
  shows what a stricter rule would buy. Switching to it would mean re-freezing the detector,
  decided at review, and it costs genuine insertional Taglish.
* **Small strata.** The `undetermined` stratum (12 sentences) is a census. Its rate has a wide
  CI, but its weight in the estimate is tiny.
