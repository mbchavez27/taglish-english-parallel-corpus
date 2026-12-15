# Phase 2 · Detector validation

**Status:** draft · **Depends on:** 0, 1 · **Hardware:** local (3050) · **Human time:** 15–20 h

## Goal

Measure the frozen v3 detector's precision and recall on a **random** sample with CIs. This is
step 5 of the pipeline in `README.md`. v1's precision came from a non-random batch, and the v2
loanword fix was found on v1's gold, so the paper needs this independent check. The same gold is also the test set for Task 1 (Phase 7).

## Inputs

* `data/processed/candidate-pool.csv` (Phase 0): `v3_label`, `sentence_id`, `review_id`, `mix_bin`.
* `02-corpus-construction/01-annotation-guidelines/taglish_definition.md` (Phase 1).
* The v1 gold via `tagenpc.gold.load_detection_gold`, for exclusions and known-answer controls.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `data/raw/annotations/keys/detector_validation_key.csv` | `sentence_id`, `v3_label`, `stratum`, `is_control`, `control_answer`, `overlap` | yes |
| `02-corpus-construction/02-detector-validation/batches/A{1,2,3}.xlsx` | blind sheets: `item_id`, `sentence`, `label` (blank), `notes` | yes |
| `data/raw/annotations/detector_validation/A{1,2,3}.xlsx` | filled sheets (raw) | yes |
| `data/processed/detector_gold_v2.csv` | adjudicated gold per item | yes |
| `02-corpus-construction/02-detector-validation/results/detector_validation.csv` | precision / recall / F1 with CIs, per-stratum rates | yes |
| `02-corpus-construction/02-detector-validation/results/detector_errors.csv` | error breakdown by type | yes |

## Notebooks & code

* **`02-corpus-construction/02-detector-validation/01-sample.ipynb`:** draws the sample,
  adds the controls and overlap, writes the key and the blind sheets, and asserts the key never
  leaks.
* **`02-corpus-construction/02-detector-validation/02-evaluate.ipynb`:** adjudication, metrics, errors,
  ablation and baselines.
* **Reused code:**
  * `tagenpc.evaluation.stratified_prf` and `paired_difference`
  * the variant logic from v1's `notebooks/04-evaluation/04-detector-ablation.ipynb` (tag `ailric-2026`)
  * `tagenpc.detector.tag_tokens_v1`, `tag_tokens_v3`, `detect_v3`

## Method

**Sample.** Seed 42, simple random sampling within each stratum. The strata are v3 labels. The
pool sizes below are v2's, for planning. The sampling notebook recomputes them from
`candidate-pool.csv` and re-runs the Neyman allocation, keeping the total at about 1,500.

| Stratum | Pool size (v2, planning) | Sampled | Why |
|---|---|---|---|
| `taglish` (accepted) | 45,890 | 900 | precision |
| `pure_en` | 15,063 | 395 | recall; Neyman allocation |
| `pure_tl` | 1,394 | 190 | recall; Neyman allocation |
| `undetermined` | 19 | 15 | near-census |
| `other_lang` (new in v3) | to be measured | near-census if under ~50, else Neyman | recall; checks the `oth_max` cutoff |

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
* `stratified_prf` with strata = v3 labels and stratum sizes from the pool, using 10,000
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

**Ablation.** Re-run v1's detector-ablation variants on the new gold, so the gaps are tested
on data that did not suggest the fixes:
* v1 vs v2 vs v3
* v3 at k = 1, 2 and 3 and under the ≥ 20%-each ratio rule: the threshold sensitivity, with precision and recall this time
* v3 without each new label (`NE`, `MIX`, `OTH`)
* v3 with and without v1's 2–3-letter `langid` skip (the open short-string cutoff in `ROADMAP.md`)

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
- [ ] The paired differences v1-vs-v2 and v2-vs-v3 are reported on the new gold.
- [ ] Precision and recall at k = 1, 2 and 3 and under the ratio rule are reported, which justifies k = 1.

## Risks & open questions

* **Precision below about 0.90** would raise the cost of Phase 3. The k = 2 row of the ablation
  shows what a stricter rule would buy. Switching to it would be a new frozen detector version,
  decided at review, and it costs genuine insertional Taglish (about 3 per false positive removed
  on v1's gold).
* **Small strata.** The `undetermined` stratum (19 sentences) is a near-census. Its rate has a wide
  CI, but its weight in the estimate is tiny.
