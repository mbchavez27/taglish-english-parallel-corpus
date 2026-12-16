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

* `corpus/tagenpc/*.csv`
* `data/interim/task3/*.jsonl`
* `data/processed/output_eval_gold.csv`, `detector_gold.csv`
* The raw annotation sheets (for agreement)

## Outputs

* All tables go to `04-evaluation/02-metrics-and-analysis/results/`, and all figures to `04-evaluation/02-metrics-and-analysis/figures/`, as PNG at 200 dpi.
* CPU-deterministic tables are hashed.
* Model-score tables (COMET family, LaBSE) are frozen in `data/interim/task3_scores/` and hashed.
  The analysis tables derived from them are hashed too.

## Scripts (`04-evaluation/02-metrics-and-analysis/`, one task each)

Detector validation and its ablation live in Phase 2's sub-stage (`02-corpus-construction/02-detector-validation/`), and
Phase 7's combined results script lives in `03-benchmark/02-extra-tasks/`.

**`annotation_agreement.py`**
* Per phase (2, 3, 5):
  * Cohen's κ pairwise, linear-weighted κ for ordinal labels, Krippendorff's α
  * raw agreement, and PABAK where prevalence is extreme
  * the control catch rate per annotator
* → `agreement_summary.csv`

**`task3_semantic_metrics.py`**
* **Reference-based:** chrF++ and BLEU (sacreBLEU, signatures recorded), COMET `Unbabel/wmt22-comet-da`.
* **Reference-free:** CometKiwi `Unbabel/wmt22-cometkiwi-da`, LaBSE cosine (pinned revision).
* **Both:** xCOMET.
* **Untranslated rate:** the share of output tokens that GlotLID tags as Tagalog.
* One row per (system, prompt). Seed 42 for any sampling.

**`task3_sentiment_preservation.py`**
* Source gold `sentiment` vs the output's sentiment (both `positive` / `negative` / `neutral` / `mixed`):
  * human labels (Phase 5) for the three human-evaluated systems
  * the pinned cardiffnlp XLM-R for all systems (replaced by the fine-tuned model in Phase 7). It has
    no `mixed` class, so the automatic rate uses `positive` / `negative` / `neutral` sources only;
    `mixed` sources are reported from the Phase 5 human labels
* Metrics:
  * preservation rate: the output label equals the source label
  * polarity flip rate: `positive` ↔ `negative`
  * the 4×4 label matrix (e.g. how often `mixed` or `negative` becomes `neutral`)
  * joint preservation: accepted **and** same label
  * per source label, with CIs (the test set has at least 150 `negative` and 150 `neutral`)
* **Model–human agreement** is reported against the human–human sentiment agreement from Phase 3,
  which is the ceiling.

**`task3_breakdowns.py`**
* Every main metric is broken down by:
  * `mix_bin` (low/mid/high CMI, from `candidate-pool.csv`; fixed cut points CMI 20/40)
  * source sentiment label
  * `has_mix` (a Tagalog affix on an English root), compared within each `mix_bin` and in a logistic
    regression, preserved ~ system + `mix_bin` + `has_mix` + source label, so mixing level does not
    stand in for affixes; part of the Holm family
* Each breakdown is reported on the test set and reweighted to the natural distribution
  (`p_include` from Phase 3).
* It also covers presence of intensifiers, particles and negation, using word lists in
  `data/external/wordlists/`. Each list is documented with its source.

**`statistical_significance.py`**
* Paired bootstrap (sacreBLEU `PairedTest`, 1,000 resamples) for BLEU and chrF++.
* Paired bootstrap of the mean for COMET-family scores and LaBSE.
* McNemar for accept/reject and sentiment preservation.
* Holm correction within each family of comparisons.
* The comparisons are planned in advance: each SEA-LION model vs its base, and the best seq2seq vs
  the best LLM.

**`metric_human_agreement.py`**
* Segment-level: Kendall τ / point-biserial between each metric and human accept, and Spearman
  with severity.
* System-level: rank agreement.

**`prompt_robustness.py`**
* Kendall τ between system rankings under p1, p2 and p3.
* The spread of each metric across prompts.

## Method notes

* Use sacreBLEU's `PairedTest` for paired significance, and run LaBSE at a pinned revision with
  deterministic CPU settings.
* Every script reads frozen inputs only. Nothing calls a model except the scoring scripts, and
  their outputs are frozen.

## Acceptance criteria

- [ ] Every table listed above exists. Its key finding is written in the sub-stage README's Results.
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
