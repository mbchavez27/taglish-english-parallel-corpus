# Phase 2 · Detector validation

**Status:** draft · **Depends on:** 0, 1 · **Hardware:** local (3050) · **Human time:** 15–20 h

## Goal

Measure the frozen v2 detector's precision and recall on a **random** sample with CIs. v1's
precision came from a non-random batch, and the loanword fix was found on v1's gold, so the
paper needs this independent check. The same gold is also the test set for Task 1 (Phase 7).

## Inputs

* `data/processed/sentence-pool.csv`: `v2_label` and the `sentence_id` / `review_id` added in Phase 0.
* `docs/annotation/taglish_definition.md` (Phase 1).
* The v1 gold via `tagenpc.gold.load_detection_gold`, for exclusions and known-answer controls.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `data/raw/annotations/keys/detector_validation_key.csv` | `sentence_id`, `v2_label`, `stratum`, `is_control`, `control_answer`, `overlap` | yes |
| `docs/annotation/batches/detector_validation/A{1,2,3}.xlsx` | blind sheets: `item_id`, `sentence`, `label` (blank), `notes` | yes |
| `data/raw/annotations/detector_validation/A{1,2,3}.xlsx` | filled sheets (raw) | yes |
| `data/processed/detector_gold_v2.csv` | adjudicated gold per item | yes |
| `outputs/results/detector_validation.csv` | precision / recall / F1 with CIs, per-stratum rates | yes |
| `outputs/results/detector_errors.csv` | error breakdown by type | yes |

## Notebooks & code

* **`notebooks/02-corpus-construction/01-detector-validation-sample.ipynb`:** draws the sample,
  adds the controls and overlap, writes the key and the blind sheets, and asserts the key never
  leaks.
* **`notebooks/04-evaluation/02-detector-validation.ipynb`:** adjudication, metrics, errors,
  ablation and baselines.
* **Reused code:**
  * `tagenpc.evaluation.stratified_prf` and `paired_difference`
  * the variant logic from `04-evaluation/04-detector-ablation.ipynb`
  * `tagenpc.detector.tag_tokens_v1`

## Method

**Sample.** Seed 42, simple random sampling within each stratum:

| Stratum | Pool size (v2) | Sampled | Why |
|---|---|---|---|
| `taglish` (accepted) | 45,890 | 900 | precision |
| `pure_en` | 15,063 | 395 | recall; Neyman allocation |
| `pure_tl` | 1,394 | 190 | recall; Neyman allocation |
| `undetermined` | 19 | 15 | near-census |

* **Rejected strata use Neyman allocation** (n_h ∝ N_h · S_h). In the v1 audit, about 1% of
  `pure_en` and 55% of `pure_tl` sentences were really Taglish, so most of the uncertainty in the
  false-negative count sits in `pure_tl`.
* Proportional allocation would give `pure_tl` only about 50 items. The stratified estimator
  re-weights by pool size, so oversampling `pure_tl` adds no bias.
* Sentences judged in v1 (the batch, the audit and the practice round) are excluded.

**Known-answer controls.**
* 8% of items (about 120).
* They are drawn from v1 gold items that all three v1 annotators labelled the same way.
* The answer lives only in the key.

**Overlap.**
* 15% of non-control items go to all annotators.
* The rest are split evenly across annotators.

**Adjudication.**
* Majority vote on the overlap items, and the adjudicator decides ties.
* Single-annotated items take that annotator's label.

**Metrics.**
* `stratified_prf` with strata = v2 labels and stratum sizes from the pool, using 10,000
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
* other

**Ablation.** Re-run the `04-detector-ablation` variants on the new gold, so the v1 vs v2 gap is
tested on data that did not suggest the fix.

**Baselines.**
* GlotLID and fastText `lid.176` at token level, with the same "≥ 1 FIL and ≥ 1 ENG" rule.
* calamanCy is reported in Phase 7 (Task 1).

## Human work

* 1,500 items + 120 controls + overlap (15% of 1,500 labelled by two more annotators ≈ 450 extra) ≈ 2,070 labels.
* At about 25 s per label, that is about 14–15 h.
* Plus about 2 h of adjudication.

## Acceptance criteria

- [ ] The export notebook asserts that no key column (`v2_label`, `stratum`, `is_control`,
  `control_answer`) appears in any sheet. Items are shuffled, so nothing can be inferred from
  their order.
- [ ] Control catch rate ≥ 90% per annotator. Otherwise that annotator's batch is reviewed.
- [ ] Precision, recall and F1 are reported with 95% CIs.
- [ ] Two runs of the evaluation notebook give the same hash.
- [ ] The v1-vs-v2 paired difference is reported on the new gold.

## Risks & open questions

* **Precision below about 0.90** would raise the cost of Phase 3. In that case, consider a
  stricter rule (≥ 2 tokens of the minority language) before Phase 3. That would be a new frozen
  detector version, decided at review.
* **Small strata.** The `undetermined` stratum (19 sentences) is a near-census. Its rate has a wide
  CI, but its weight in the estimate is tiny.
