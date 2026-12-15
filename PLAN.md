# TagEnPC v2 plan

TagEnPC v2 is a sentiment-labelled Taglish–English parallel corpus with a four-task benchmark. The
target journal is *Language Resources and Evaluation* (LRE), with ACM TALLIP as the fallback.

This file holds the cross-phase plan. Each phase has its own `SPEC.md` in its sub-stage folder. A phase is built only after its spec is **approved**, and each built
phase gets its own branch and PR.

| Phase | Spec | Part | Depends on | Status |
|---|---|---|---|---|
| 0 | [Candidate pool](01-preprocessing/01-candidate-pool/SPEC.md) | setup | none | built (`oth_max` pending review) |
| 1 | [Guidelines and practice round](02-corpus-construction/01-annotation-guidelines/SPEC.md) | A | 0 | draft |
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
- **built:** the code and notebooks are merged.
- **verified:** the phase's acceptance criteria pass.

**Part A** is the paper's core: a validated detector, a human-labelled parallel set with sentiment,
and Taglish→English MT with human evaluation. **Part B** adds Tasks 1, 2 and 4 if time allows.

## Repository layout

Decided 2026-12-16. `main` holds only v2. v1 (the 2,184-pair corpus, its notebooks, data,
results, datasheet and provenance) is at tag `ailric-2026`, and `git checkout ailric-2026 && make reproduce`
rebuilds it.

The repository root reads as the pipeline. There are four numbered stages plus release, and each
phase is one sub-stage folder inside the stage that matches its main purpose. There is no
collection stage, because the reviews were a provided dataset. **Everything for a phase lives in
its sub-stage folder:**
* `README.md` and `SPEC.md`
* notebooks and stage-specific scripts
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

A notebook's path is `<stage>/<sub-stage>/NN-name.ipynb`. Jupyter and `nbconvert` run it from its
own folder, so it writes to `results/` and `figures/` relative to itself.

Only these folders are unnumbered:
* `corpus/`: the release.
* `web/`: the pipeline explainer.
* `tagenpc/`: the shared Python package (paths, preprocessing, detector, gold loaders,
  estimators, checksum `verify`), imported by every stage. Python can't import from folders whose
  names start with a digit.
* `data/`: shared, and organized by lifecycle because files flow between stages:
  * `raw/`: immutable inputs and human annotations. v1's gold is in `raw/annotations/v1/`.
  * `external/`: reference data from outside the pipeline, e.g. `v1-reference/`.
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
2. **Token-level language ID (Phase 0, detector v3).** Every token gets one label:

   | Label | Meaning |
   |---|---|
   | `TL` | Tagalog |
   | `EN` | English. Shopee loanwords (`seller`, `order`, `rider`, `item`, `sale`, …) count as English. |
   | `MIX` | An English root with a Tagalog affix (`nag-order`, `i-send`) |
   | `NE` | A brand, shop or product name |
   | `OTH` | A word on the documented other-language list (Cebuano, Hiligaynon) |
   | `UNIV` | A symbol, number or masked token |
   | `UNK` | A token no rule could label (mostly 2–3-letter words the tiers skip) |

3. **Inclusion rule (Phase 0).** A sentence is Taglish if it has at least one `TL` and one `EN`
   lexical token (k = 1).
   * `NE`, `UNIV`, `OTH` and `UNK` tokens don't count toward either language.
   * Each `MIX` token counts once toward both, and MIX counts are also reported separately.
   * Sentences where `OTH` tokens exceed a reported share (`oth_max`) are dropped as another
     language.
   * **Why k = 1:** the paper reports the sentence counts and precision at k = 1, 2 and 3. On v1's
     gold, k = 2 removed about three genuine Taglish sentences for every false positive. Human
     `not_taglish` judgements already remove false positives, and k = 1 keeps insertional
     switching ("Ang ganda ng quality").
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
   * **Sample:** 5,000 v3-Taglish sentences. Test candidates are stratified by silver sentiment ×
     `mix_bin`, so the test set isn't all low-mix sentences.
   * **Splits:** assigned at sampling time, before any drafting or benchmarking, so nothing leaks
     between them.
     * **Test:** 500 per polarity, frozen and hashed.
     * **Dev:** 500.
     * **Train:** 3,000.
     * No review appears in more than one split.
   * **Drafting:** Qwen2.5-7B-Instruct drafts the English translation and a sentiment suggestion.
     Test items never show the sentiment suggestion.
     * **Why Qwen and not SEA-LION:** Phase 4 evaluates the SEA-LION models as MT systems. If
       SEA-LION also drafted the references, reference-based metrics would favour it, which is the
       same bias v1 had with Gemma. Qwen is never evaluated.
   * **Verification:** annotators accept or correct each draft, so the result is the gold
     reference. They also label `sentiment_5`, `carrier` and `mixed`.
     * About 5% of items are planted controls.
     * Overlapping items are adjudicated.
     * The rate of drafts accepted unchanged is reported.

The raw data has no product-category column, so the sample can't be stratified by category.

## Decisions that apply to every phase

* **Notebooks explain themselves.** Every notebook a phase adds or changes must read as a
  description of its stage, not just as code:
  * **Stage header.** The first cell is markdown. It gives the stage's name and where it sits in
    the pipeline, its purpose, its inputs and outputs (with paths), and the spec it implements.
  * **One step per section.** Each step gets a markdown heading and a short explanation before its
    code. The explanation says what the step does, why it is needed and which decision or
    parameter it applies (for example k = 1, `oth_max` or the CMI cut points).
  * **Every code cell is explained.** Each code cell is preceded by a markdown cell describing
    what it does, and it stays small enough to match that one description.
  * **Results are read out.** After a cell that prints counts, tables or figures, a markdown cell
    says what the numbers show. For filtering steps, that includes how many items were removed and
    why.
  * **Closing summary.** The last cell sums up what the stage produced and what the next stage
    takes from it.

  This is part of every phase's acceptance: a phase isn't **built** until its notebooks meet it.
* **Repo.** v2 is built in this repository. v1 (the 2,184-pair corpus) is tagged `ailric-2026` and stays
  reproducible.
* **Unit.** One item is one sentence of 5–25 words, taken from `data/processed/candidate-pool.csv`
  (the v2 pool built in Phase 0; v1's `sentence-pool.csv` is at tag `ailric-2026`).
  Every item has a stable `sentence_id` and the `review_id` of the review it came from, and every
  file joins on `sentence_id`.
* **Taglish detector.** Detector v3 (`tagenpc/detector.py::detect_v3`) is built in Phase 0
  and frozen at the end of it. Phase 2 validates v3, not v2.
  * v3 is the v2 tagger plus the `MIX`, `NE`, `OTH`, `UNIV` and `UNK` labels, and it uses the k = 1 rule
    (see the pipeline above).
  * v2 (v1 with five loanwords counted as English; precision 0.920 and F1 0.947 on v1's gold)
    stays as history and as an ablation point.
  * Human `not_taglish` judgements are always final.
* **Reproducibility.**
  * `SEED = 42` everywhere, and greedy decoding for every generator.
  * Model revisions, GGUF file hashes and package versions are recorded in
    `data/run_manifest.json`.
  * CPU-deterministic outputs are hashed in `checksums.sha256`.
  * GPU/LLM outputs are frozen in `data/interim/` and hashed, as the v1 API outputs are.
* **Hidden keys.** Control answers and detector labels live in `data/raw/annotations/keys/`.
  Annotators only ever receive files from a sub-stage's `batches/` folder, and every export notebook
  asserts that no key column leaks into them.
* **Hardware.**
  * Local RTX 3050: detection, sampling, merges, NLLB and LaBSE.
  * Colab T4: Qwen drafting, XLM-R fine-tuning, the 8–9B LLMs and COMET.
  * Kaggle T4: overflow for long runs.

## Facts the specs rely on (checked 2026-12-13)

* The raw `rating` column is **100% empty**, so sentiment strata must come from a model's silver
  labels.
* The pinned XLM-R sentiment model labels the v1 corpus 1,818 positive / 205 neutral / 161
  negative. Extrapolated to the pool, that is about 3.4k negative and 4.3k neutral sentences.
  Phase 3 checks the real counts before sampling.
* v1's κ = 0.573 measures agreement on *translation acceptance*. It is not a sentiment baseline.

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
