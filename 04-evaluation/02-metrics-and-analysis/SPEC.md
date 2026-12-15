# Phase 6 · Evaluation (Part A results)

**Status:** draft · **Depends on:** 2, 3, 4, 5 · **Hardware:** 3050, plus a T4 for the COMET family · **Human time:** none

## Goal

Turn the frozen annotations and system outputs into the paper's tables and figures:
- annotation reliability
- Task 3 semantic quality and sentiment preservation
- breakdowns by code-mixing and by which language carries the sentiment
- significance tests
- how well automatic metrics track human judgement
- whether system rankings survive a prompt change

## Inputs

* `corpus/tagenpc-v2/*.csv`
* `data/interim/task3/*.jsonl`
* `data/processed/output_eval_gold.csv`, `detector_gold_v2.csv`
* The raw annotation sheets (for agreement)

## Outputs

* All tables go to `04-evaluation/02-metrics-and-analysis/results/`, and all figures to `04-evaluation/02-metrics-and-analysis/figures/`, as PNG at 200 dpi.
* CPU-deterministic tables are hashed.
* Model-score tables (COMET family, LaBSE) are frozen in `data/interim/task3_scores/` and hashed.
  The analysis tables derived from them are hashed too.

## Notebooks (`04-evaluation/02-metrics-and-analysis/`, one task each)

Detector validation and its ablation live in Phase 2's sub-stage (`02-corpus-construction/02-detector-validation/`), and
Phase 7's combined results notebook lives in `03-benchmark/02-extra-tasks/`.

**`01-annotation-agreement`**
* Per phase (2, 3, 5):
  * Cohen's κ pairwise, linear-weighted κ for ordinal labels, Krippendorff's α
  * raw agreement, and PABAK where prevalence is extreme
  * the control catch rate per annotator
* → `agreement_summary.csv`

**`02-task3-semantic-metrics`**
* **Reference-based:** chrF++ and BLEU (sacreBLEU, signatures recorded), COMET `Unbabel/wmt22-comet-da`.
* **Reference-free:** CometKiwi `Unbabel/wmt22-cometkiwi-da`, LaBSE cosine (pinned revision from v1).
* **Both:** xCOMET.
* **Untranslated rate:** the share of output tokens that GlotLID tags as Tagalog.
* One row per (system, prompt). Seed 42 for any sampling.

**`03-task3-sentiment-preservation`**
* Source gold `sentiment_5` vs the output's sentiment:
  * human labels (Phase 5) for the three human-evaluated systems
  * the pinned cardiffnlp XLM-R for all systems (replaced by the fine-tuned model in Phase 7)
* Metrics:
  * polarity flip rate
  * attenuation: the 5-point distance moves toward 3 without a flip
  * the 5×5 flip matrix
  * joint preservation: accepted **and** same polarity
* **Model–human agreement** is reported against the human–human sentiment agreement from Phase 3,
  which is the ceiling. It is *not* compared with v1's κ = 0.573, which measured translation
  acceptance.

**`04-task3-breakdowns`**
* Every main metric is broken down by:
  * `mix_bin` (low/mid/high CMI, from `candidate-pool.csv`; fixed cut points CMI 20/40)
  * sentiment carrier (FIL / ENG / BOTH)
  * the mixed flag
* It also covers presence of intensifiers, particles and negation, using word lists in
  `data/external/wordlists/`. Each list is documented with its source.

**`05-statistical-significance`**
* Paired bootstrap (sacreBLEU `PairedTest`, 1,000 resamples) for BLEU and chrF++.
* Paired bootstrap of the mean for COMET-family scores and LaBSE.
* McNemar for accept/reject and polarity preservation.
* Holm correction within each family of comparisons.
* The comparisons are planned in advance: each SEA-LION model vs its base, and the best seq2seq vs
  the best LLM.

**`06-metric-human-agreement`**
* Segment-level: Kendall τ / point-biserial between each metric and human accept, and Spearman
  with severity.
* System-level: rank agreement.

**`07-prompt-robustness`**
* Kendall τ between system rankings under p1, p2 and p3.
* The spread of each metric across prompts.

## Method notes

* Re-use the v1 helpers where possible: the sacreBLEU `PairedTest` call pattern, and the LaBSE
  revision and deterministic CPU settings from v1's `notebooks/04-evaluation/02-alignment-metrics.ipynb` (tag `ailric-2026`).
* Every notebook reads frozen inputs only. Nothing calls a model except the score notebooks, and
  their outputs are frozen.

## Acceptance criteria

- [ ] Every table listed above exists. Each has a markdown summary in its notebook giving the
  key finding.
- [ ] Re-running from frozen inputs gives identical hashes for the deterministic tables.
- [ ] Every comparison reported as significant survives Holm correction. Otherwise it is reported
  as not significant.
- [ ] Sentiment-preservation results are reported both per class and macro-averaged.

## Risks & open questions

* **Gated COMET models.** CometKiwi and xCOMET need `HF_TOKEN` and acceptance of their licences.
  xCOMET-XL needs a T4.
* **Reference bias.** Test references are Qwen-seeded and then corrected. Report each
  reference-based metric next to its reference-free counterpart, and lean on human results for
  claims.
