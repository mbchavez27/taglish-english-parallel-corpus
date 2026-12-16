# TagEnPC plan

TagEnPC asks: **when MT systems and LLMs translate Taglish into English, do they keep both the
meaning and the sentiment?** The paper contributes three things (decided 2026-12-16):

1. **A Taglish corpus:** 45,897 Taglish sentences, labelled by a rule-based detector (**silver**;
   its precision and recall are measured on a random human-validated sample), with silver word-level
   language labels and code-mixing scores.
2. **A Taglish–English parallel corpus:** about 5,000 **gold** pairs, each with a human-verified
   English translation and a human sentiment label on the Taglish (`positive` / `negative` /
   `neutral` / `mixed`, the label set of SentiTaglish).
3. **A preservation benchmark:** a frozen test set and scripts that measure whether MT systems and
   LLMs keep the **meaning** and the **sentiment** when translating Taglish into English, by
   sentiment class, mixing level and mixed words (Tagalog affixes on English roots, `nag-order`).

It fills gaps in existing Filipino benchmarks: Batayan (Montalan et al., ACL 2025) has Taglish only
from 2016 election tweets and evaluates MT only on translated Tagalog (FLORES-200); PACUTE tests
Filipino word structure but not Tagalog affixes on English roots. Tasks 1, 2 and 4 stay optional.

The
target journal is *Language Resources and Evaluation* (LRE), with ACM TALLIP as the fallback.

This file holds the cross-phase plan. Each phase has its own `SPEC.md` in its sub-stage folder. A phase is built only after its spec is **approved**, and each built
phase gets its own branch and PR.

| Phase | Spec | Part | Depends on | Status |
|---|---|---|---|---|
| 0 | [Candidate pool](01-preprocessing/01-candidate-pool/SPEC.md) | setup | none | built |
| 1 | [Guidelines and practice round](02-corpus-construction/01-annotation-guidelines/SPEC.md) | A | 0 | built (waiting on annotations) |
| 2 | [Detector validation](02-corpus-construction/02-detector-validation/SPEC.md) | A | 0, 1 | draft |
| 3 | [Parallel + sentiment set](02-corpus-construction/03-parallel-set/SPEC.md) | A | 0, 1, 2 (pool exclusions) | draft |
| 4 | [Task 3: Taglish→English MT generation](03-benchmark/01-translation/SPEC.md) | A | 3 (test split) | draft |
| 5 | [Human evaluation of MT outputs](04-evaluation/01-human-eval/SPEC.md) | A | 4 | draft |
| 6 | [Evaluation](04-evaluation/02-metrics-and-analysis/SPEC.md) | A | 2, 3, 4, 5 | draft |
| 7 | [Tasks 1, 2 and 4](03-benchmark/02-extra-tasks/SPEC.md) | B | 2, 3 | draft |
| 8 | [Release and writing](05-release/SPEC.md) | release | 6 (and 7 if done) | draft |

**Status values:**
- **draft:** written, not reviewed.
- **approved:** the user has signed off and building may start.
- **built:** the code and scripts are merged.
- **verified:** the phase's acceptance criteria pass.

**Part A** is the paper's core: the silver Taglish corpus with a validated detector, the gold
parallel set with sentiment, and the preservation benchmark (Taglish→English MT with human
evaluation of meaning and sentiment). **Part B** adds Tasks 1, 2 and 4 if time allows.

## Repository layout

Decided 2026-12-16. The repository root reads as the pipeline. There are four numbered stages plus release, and each
phase is one sub-stage folder inside the stage that matches its main purpose. There is no
collection stage, because the reviews were a provided dataset. **Everything for a phase lives in
its sub-stage folder:**
* `README.md` and `SPEC.md`
* its scripts
* `results/` (tables) and `figures/`
* `batches/` (annotator sheets), where the phase has annotation

| Stage | Sub-stage | Phase |
|---|---|---|
| `01-preprocessing` | `01-candidate-pool` | 0 |
| `02-corpus-construction` | `01-annotation-guidelines` | 1 |
| | `02-detector-validation` | 2 |
| | `03-parallel-set` | 3 |
| `03-benchmark` | `01-translation` | 4 |
| | `02-extra-tasks` | 7 |
| `04-evaluation` | `01-human-eval` | 5 |
| | `02-metrics-and-analysis` | 6 |
| `05-release` | none | 8 |

A script's path is `<stage>/<sub-stage>/<name>.py`; the `Makefile` and the sub-stage README give
the run order. Scripts find the repo through `tagenpc.paths`, so they run from any directory, and
write to `results/` and `figures/` next to themselves. Plain scripts, like published Filipino NLP
repos (FilBench, calamanCy): notebooks are fine for local exploring but are never committed
(`*.ipynb` is ignored). Colab/Kaggle steps run the same scripts (`python <script>.py`).

Only these folders are unnumbered:
* `corpus/`: the release.
* `web/`: the pipeline explainer.
* `tagenpc/`: the shared Python package (paths, preprocessing, detector, CMI,
  annotation loaders, estimators, checksum `verify`), imported by every stage. Python can't import from folders whose
  names start with a digit.
* `data/`: shared, and organized by lifecycle because files flow between stages:
  * `raw/`: immutable inputs and human annotations. `raw/annotations/prior/` holds sentences judged
    in earlier annotation rounds on these reviews; they are only excluded from new samples.
  * `external/`: reference data from outside the pipeline.
  * `interim/`: frozen model and API outputs.
  * `processed/`: deterministic intermediates.
  * `run_manifest.json`: model and run metadata, written by several phases.

## Corpus construction pipeline

Decided 2026-12-15. Six steps take the raw reviews to the released splits. Each step logs how many
items it removes, and `01-preprocessing/01-candidate-pool/results/pipeline_flow.csv` (step, items in, items removed, reason)
becomes the paper's flow table.

1. **Cleaning (Phase 0).** Normalize Unicode and whitespace, strip Shopee's template fields, remove
   exact and near-duplicate sentences (normalized key: lowercase, letters and spaces only), and keep
   sentences of 5–25 words.
   * Language ID runs on a lowercased copy in which URLs, numbers, prices (₱, `3pcs`) and emoji are
     masked.
   * The original text is kept for translation.
2. **Token-level language ID (Phase 0).** Every token gets one label:

   | Label | Meaning |
   |---|---|
   | `TL` | Tagalog |
   | `EN` | English. Shopee loanwords (`seller`, `order`, `rider`, `item`, `sale`, …) count as English. |
   | `MIX` | An English root with a Tagalog affix (`nag-order`, `i-send`) |
   | `NE` | A brand, shop or product name |
   | `UNIV` | A symbol, number or masked token |
   | `UNK` | A token no rule could label (mostly 2–3-letter words the tiers skip) |

3. **Inclusion rule (Phase 0).** A sentence is Taglish if it has at least one `TL` and one `EN`
   lexical token (k = 1).
   * `NE`, `UNIV` and `UNK` tokens don't count toward either language.
   * Each `MIX` token counts once toward both, and MIX counts are also reported separately.
   * Other Philippine languages (e.g. Cebuano) are not detected. The corpus is Tagalog–English only,
     and the human `not_taglish` judgements (Phases 2–3) reject such sentences.
   * **Why k = 1:** a single inserted word ("Ang ganda ng quality") is the most common way Taglish
     mixes, and a stricter k drops it. Human `not_taglish` judgements remove the false positives
     k = 1 lets in. The paper reports sentence counts, precision and recall (Phase 2) at k = 1, 2
     and 3.
   * **Ratio rule as sensitivity only:** a stricter "each language ≥ 20% of lexical tokens"
     rule (CMI ≥ 20) is reported next to k = 1, 2 and 3, but it doesn't decide inclusion,
     because it would drop the insertional switching that k = 1 keeps on purpose.
4. **Describing the mixing (Phase 0).** Each sentence gets a CMI, a switch-point count, a
   `mix_bin` and a `dominant_lang`. The corpus reports the distribution, and Phases 3 and 6 use
   the bins.
   * **`mix_bin`** uses fixed CMI cut points, not terciles: `low` is CMI < 20 (insertional),
     `mid` is 20 ≤ CMI < 40 (one language dominant) and `high` is CMI ≥ 40 (balanced, 40–60%
     each).
   * **`dominant_lang`** is `tl`, `en` or `tie`. With `mix_bin` it gives TL-dominant, balanced
     and EN-dominant Taglish without adding strata.
   * **Bins are cut on CMI itself.** When a sentence has no MIX tokens, CMI = 100 × the
     minority language's share, so CMI 20 means "20% English (or Tagalog)". MIX tokens raise
     both counts, so for them the equivalence is only approximate.
5. **Human validation of the detector (Phase 2).** A stratified random sample of about 1,500
   sentences, mostly accepted ones plus some rejected ones. Annotators answer one question: is this
   genuinely Taglish?
   * It gives precision, recall from the rejected sample, and κ on a double-annotated overlap.
   * Human `not_taglish` judgements are final everywhere.
6. **Final selection, drafting and verification (Phase 3).**
   * **Sample:** 5,000 detector-Taglish sentences. The test set is a 3 × 3 grid: 500 `positive`,
     500 `negative` and 500 `neutral`, each split evenly across low/mid/high `mix_bin` (`mixed` is
     reported as it comes), with at least 200 sentences containing a `MIX` word. Silver sentiment is
     used only to over-sample candidates; every test item records its inclusion probability so
     results can be reweighted to the natural distribution.
   * **Splits:** assigned at sampling time, before any drafting or benchmarking, so nothing leaks
     between them.
     * **Test:** 1,500 (500 per sentiment class), frozen and hashed.
     * **Dev:** 500.
     * **Train:** 3,000.
     * No review appears in more than one split.
   * **Drafting:** Qwen2.5-7B-Instruct drafts the English translation only; annotators label
     sentiment without a suggestion.
     * **Why Qwen and not SEA-LION:** Phase 4 evaluates the SEA-LION models as MT systems. If
       SEA-LION also drafted the references, reference-based metrics would favour it. Qwen is never
       evaluated.
   * **Verification:** annotators accept or correct each draft, so the result is the gold
     reference. They also give one sentiment label: `positive`, `negative`, `neutral` or `mixed`
     (SentiTaglish's label set, per sentence). The gold sentiment on the source is what the
     preservation benchmark compares each translation against.
     * About 5% of items are planted controls.
     * Overlapping items are adjudicated.
     * The rate of drafts accepted unchanged is reported.

The raw data has no product-category column, so the sample can't be stratified by category.

## Decisions that apply to every phase

* **Scripts explain themselves** (decided 2026-12-16; replaces the notebook rule). Every script a
  phase adds must read as a description of its step, not just as code:
  * **Module docstring.** The stage and where it sits in the pipeline, its purpose, its inputs and
    outputs (with paths), the spec it implements and the command that runs it.
  * **One function per step.** Each step is a function whose docstring says what it does, why it is
    needed and which decision or parameter it applies (for example k = 1 or the CMI cut points).
    `main()` calls the steps in order, and `argparse` gives the paths (defaults from
    `tagenpc.paths`).
  * **Invariants are asserted** (unique IDs, flow tables that balance, no key column in a batch).
  * **A run summary is printed:** counts, removals and the result tables. Its numbers are written
    into the sub-stage README's **Results** after a run.
  * **Figures come from `plot_*.py` scripts** that take `--input` and `--output`.

  This is part of every phase's acceptance: a phase isn't **built** until its scripts meet it.
* **Unit.** One item is one sentence of 5–25 words, taken from `data/processed/candidate-pool.csv`
  (built in Phase 0).
  Every item has a stable `sentence_id` and the `review_id` of the review it came from, and every
  file joins on `sentence_id`.
* **Taglish detector.** The detector (`tagenpc/detector.py::detect`) is built in Phase 0 and
  frozen at the end of it; Phase 2 validates it as built.
  * Three tiers (lexicon → Tagalog affixes → `langid`) plus the `MIX`, `NE`, `UNIV` and `UNK`
    labels, with the k = 1 rule (see the pipeline above).
  * Human `not_taglish` judgements are always final.
* **Reproducibility.**
  * `SEED = 42` everywhere, and greedy decoding for every generator.
  * Model revisions, GGUF file hashes and package versions are recorded in
    `data/run_manifest.json`.
  * CPU-deterministic outputs are hashed in `checksums.sha256`.
  * GPU/LLM outputs are frozen in `data/interim/` and hashed.
* **Guides inside every annotator workbook** (decided 2026-12-16). Each workbook sent to annotators
  has guide sheets rendered from the guideline `.md` files by `tagenpc.workbook.add_guide_sheet`,
  next to an Instructions sheet: `Guide - Taglish`, `Guide - Sentiment` and, from Phase 3,
  `Guide - Translation`. The `.md` files stay the single source; after a guideline change the
  workbooks are regenerated.
* **Hidden keys.** Control answers and detector labels live in `data/raw/annotations/keys/`.
  Annotators only ever receive files from a sub-stage's `batches/` folder, and every export script
  asserts that no key column leaks into them.
* **No review text in the public repo** (decided 2026-12-16). There is no permission to share the
  Shopee reviews yet, so the raw data, every file derived from it that contains review sentences
  (pool, annotations, batches, result tables that list sentences, the release splits) and the
  answer keys are git-ignored and kept locally. `checksums.sha256` still records their hashes, so
  `make verify` checks them on a machine that has the data. Short quotes in the guidelines' worked
  examples stay.
* **Hardware.**
  * Local RTX 3050: detection, sampling, merges, NLLB and LaBSE.
  * Colab T4: Qwen drafting, XLM-R fine-tuning, the 8–9B LLMs and COMET.
  * Kaggle T4: overflow for long runs.

## Facts the specs rely on (checked 2026-12-13)

* The raw `rating` column is **100% empty**, so sentiment strata must come from a model's silver
  labels.
* On an earlier 2,184-sentence sample of these reviews, the pinned XLM-R sentiment model gave
  1,818 positive / 205 neutral / 161 negative. Extrapolated to the pool, that is about 3.4k negative
  and 4.3k neutral sentences. Phase 3 checks the real counts before sampling.

## Estimated human time (authors + one adjudicator)

These are planning figures. Phase 1's practice round will replace them with measured
per-item times.

| Phase | Hours |
|---|---|
| 1 Guidelines + practice | 6–10 |
| 2 Detector validation | 15–20 |
| 3 Parallel + sentiment set | 100–120 |
| 5 MT output evaluation | 60–80 |
| **Total** | **≈ 180–230** |
