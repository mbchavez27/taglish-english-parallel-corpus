# Phase 1 · Guidelines and practice round

**Status:** draft · **Depends on:** 0 · **Hardware:** local · **Human time:** 6–10 h

## Goal

Write the three annotation guidelines every later phase uses and test them on a small practice
round. A reviewer of a resource paper reads the guidelines and the agreement first, so the rules
must be explicit before any real batch goes out.

## Inputs

* `02-corpus-construction/01-annotation-guidelines/v1/codebook_detection_audit.md`: the existing Taglish rule and its gold examples.
* `02-corpus-construction/01-annotation-guidelines/v1/translation_validation_guidelines.md`: the v1 translation rules, used as the
  starting point.
* `data/processed/candidate-pool.csv` (Phase 0), for sampling the practice items.

## Outputs

| Path | Content |
|---|---|
| `02-corpus-construction/01-annotation-guidelines/taglish_definition.md` | what counts as Taglish, with examples and edge cases |
| `02-corpus-construction/01-annotation-guidelines/sentiment_guidelines.md` | the 5-point scale, sentiment-carrier language, the mixed flag |
| `02-corpus-construction/01-annotation-guidelines/translation_checklist.md` | accept/reject, the reason taxonomy, severity |
| `02-corpus-construction/01-annotation-guidelines/batches/*.xlsx` | 50-item practice workbook, one sheet per annotator |
| `data/raw/annotations/practice/*.xlsx` | filled practice workbooks (raw, never edited) |
| `02-corpus-construction/01-annotation-guidelines/results/practice_agreement.csv` | agreement per task |
| `02-corpus-construction/01-annotation-guidelines/CHANGELOG.md` | guideline revisions and the reason for each |

## Notebooks & code

* **`02-corpus-construction/01-annotation-guidelines/01-practice-round.ipynb`:**
  * Draws 50 items (seed 42) from the pool, excluding everything judged in v1. Use the
    `tagenpc.gold.load_detection_gold` sentences for the exclusion.
  * Writes the practice workbook.
  * After annotation, scores agreement with `sklearn.metrics.cohen_kappa_score` (linear-weighted
    for sentiment) and `krippendorff.alpha`.

## Method

**Taglish definition.**
* A sentence is Taglish if it has ≥ 1 Filipino word and ≥ 1 English word.
* **Loanwords** (`seller`, `order`, `size`) count as English.
* **Absorbed words** (`presyo`, `sapatos`) count as Filipino.
* **Names and brands** (`Shopee`, `J&T`) count as neither.
* **Intra-word switches** (`nag-order`) count as both languages.
* **Labels:** `taglish` / `pure_en` / `pure_tl` / `unclear`, the same as the audit codebook, so
  v1 and v2 gold stay comparable.

**Sentiment scale.**

| Label | Score | Polarity |
|---|---|---|
| very negative | 1 | negative |
| negative | 2 | negative |
| neutral | 3 | neutral |
| positive | 4 | positive |
| very positive | 5 | positive |

Each item also gets:
* `carrier` ∈ {FIL, ENG, BOTH, NONE}: which language carries the sentiment.
* `mixed` ∈ {0, 1}: whether opposing sentiments appear.

Decision rules are needed for:
* sarcasm: label the intended sentiment and set a note
* a complaint about delivery but praise for the product: `mixed = 1`, and the label is the overall
  sentiment
* a neutral factual report: 3

**Translation checklist.**
* `accept` ∈ {1, 0}.
* If rejected: one `reason` from {meaning error, omission, addition, sentiment change, untranslated
  Taglish, fluency, other}.
* If rejected: one `severity` from {minor, major, critical}:
  * **minor:** the meaning is intact but the phrasing is off
  * **major:** part of the meaning is lost or changed
  * **critical:** the meaning or the sentiment is wrong
* A rejected draft needs a corrected translation.

**Practice round.**
* 50 items, all three tasks, labelled independently by every annotator.
* The round also records the minutes taken, which replace the hour estimates in the specs
  README.

## Human work

* About 2 h to draft the guidelines.
* 50 items × 3 tasks per annotator: about 1–1.5 h each.
* About 1 h of adjudication discussion.

## Acceptance criteria

- [ ] All three guidelines exist, and each has ≥ 10 worked examples, including edge cases.
- [ ] Agreement on the practice items:
  - Taglish: κ ≥ 0.7
  - sentiment: linear-weighted κ ≥ 0.6 on 5 points
  - translation accept: κ ≥ 0.6

  Otherwise, a guideline revision is logged in `CHANGELOG.md` and a second 30-item round is run.
- [ ] Per-item minutes are recorded for each task.

## Risks & open questions

* **Is 5 points reliable?** Annotators often disagree on 4 vs 5. If weighted κ is low, keep 5
  points for release but report the 3-way polarity κ as the primary agreement number.
* **Annotator roster.** The number of annotators (two authors + an adjudicator?) and their
  backgrounds (native Tagalog speakers?) are needed for the datasheet.
