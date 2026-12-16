# Phase 1 · Guidelines and practice round

**Status:** built (2026-12-16); waiting on the practice annotations · **Depends on:** 0 ·
**Hardware:** local · **Human time:** about 4–5 h (two annotators + adjudication)

## Goal

Write the three annotation guidelines every later phase uses, and test the Taglish and sentiment
guidelines on a 50-item practice round. A reviewer of a resource paper reads the guidelines and the
agreement first, so the rules must be explicit and measured before any real batch goes out.

**Decided 2026-12-16:**
* **Annotators:** two annotators label every practice item. A third person adjudicates and may also
  annotate (the scripts take two or three workbooks).
* **Translation is piloted later.** The practice round covers Taglish and sentiment only. No machine
  drafts exist before Phase 3, so the translation checklist is piloted on Phase 3's first 50 drafts,
  with the same κ gate.
* **Other languages are removed.** Any Cebuano or other non-Tagalog Philippine-language word gets
  the label `other_lang`, which removes the sentence.

## Inputs

* `prior/codebook_detection_audit.md` and `prior/translation_validation_guidelines.md`: earlier
  guidelines for these reviews, the starting point.
* `data/processed/candidate-pool.csv` (Phase 0), for sampling the practice items.
* `tagenpc.annotations.previously_annotated_sentences`, for exclusions.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `taglish_definition.md` | the five labels, which words count as what, 14 worked examples, edge cases | n/a |
| `sentiment_guidelines.md` | four labels (`positive` / `negative` / `neutral` / `mixed`), rules, 12 worked examples | n/a |
| `translation_checklist.md` | accept, reason taxonomy, severity, correction; 12 worked examples | n/a |
| `CHANGELOG.md` | guideline revisions and the reason for each | n/a |
| `data/raw/annotations/keys/practice_key.csv` | `item_id`, `sentence_id`, `detector_label`, `mix_bin`, `stratum` (hidden) | yes |
| `batches/practice_A{1,2,3}.xlsx` | blind workbooks: Instructions, Guide - Taglish, Guide - Sentiment (rendered from the `.md` guidelines), Taglish, Sentiment and Time sheets | no (xlsx embeds timestamps) |
| `data/raw/annotations/practice/practice_A*.xlsx` | filled workbooks (raw, never edited) | yes |
| `results/practice_agreement.csv` | Cohen's κ and raw agreement per pair, Krippendorff's α over all | yes |
| `results/practice_disagreements.csv` | every item where annotators differ, for adjudication | yes |
| `results/practice_minutes.csv` | minutes per task and seconds per item, per annotator | yes |

## Scripts & code

**`practice_round.py export`**
* Draws 50 items (seed 42), stratified by the detector's label so rare cases appear: 10 Taglish
  from each `mix_bin`, 12 `pure_en`, 8 `pure_tl`. Excludes `previously_annotated_sentences`.
* Shuffles them, writes the hidden key and one blind workbook per annotator, with dropdowns for
  every label. Asserts that no key column appears in any sheet.

**`practice_round.py score`** (after the workbooks come back)
* Reads the filled workbooks from `data/raw/annotations/practice/`.
* Uses `tagenpc.agreement`: Cohen's κ per pair with raw
  agreement, and Krippendorff's α over all annotators. Tasks: the 5 Taglish labels, Taglish vs not,
  sentiment (4 labels), and mixed vs not. Workbooks from the earlier 5-point export are converted
  (mixed = 1 → `mixed`; otherwise 1–2 `negative`, 3 `neutral`, 4–5 `positive`).
* Prints the gate verdict and writes the disagreements for adjudication.

## Method

**Taglish definition** (`taglish_definition.md`).
* Labels: `taglish`, `pure_en`, `pure_tl`, `other_lang`, `unclear`. Only `taglish` is kept.
* A sentence is Taglish with ≥ 1 Tagalog/Filipino word and ≥ 1 English word.
* Loanwords (`seller`, `order`, `size`) count as English; absorbed words (`presyo`, `sapatos`) as
  Filipino; affixed English words (`nag-order`) as both; names and brands as neither. These match
  the detector's rules, so human and detector labels are comparable.

**Sentiment** (`sentiment_guidelines.md`). One label per sentence, the label set of SentiTaglish
(Cosme & De Leon, 2024) applied per sentence:

| Label | Use when |
|---|---|
| `positive` | satisfied, praises, thanks, recommends |
| `negative` | complains, disappointed, a defect or problem |
| `neutral` | no evaluation, only a fact |
| `mixed` | both a positive and a negative evaluation, whichever is stronger |

* Decision rules for sarcasm (intended meaning), thanks only (`positive`) and non-review text
  (`neutral`).
* SentiTaglish does not define Mixed; this guideline does ("any both → `mixed`").
* **Decided 2026-12-16:** sentiment is kept as simple as SentiTaglish. Preservation only needs the
  same labels on the source and on each translation, and four labels agree better than a 1–5
  scale. The earlier draft's 5-point score, `carrier` and separate mixed flag were dropped.

**Translation checklist** (`translation_checklist.md`).
* `accept` ∈ {1, 0}; if rejected, one `reason` from {meaning error, omission, addition, sentiment
  change, untranslated Taglish, fluency, other}, one `severity` from {minor, major, critical}, and a
  corrected translation.

**Practice round.**
* 50 items, Taglish and sentiment, labelled independently by every annotator.
* The Time sheet records minutes per task; `practice_minutes.csv` replaces the hour estimates in
  `PLAN.md`.

## Human work

* Two annotators × 50 items × 2 tasks: about 1 h each.
* About 1 h of adjudication discussion.
* The guidelines were drafted by the authors; a native speaker should review their examples before
  the round.

## Acceptance criteria

- [x] All three guidelines exist, and each has ≥ 10 worked examples, including edge cases.
- [x] The export is deterministic (same key on every run) and asserts no key column leaks.
- [x] `score` is tested end to end on simulated workbooks; `tagenpc.agreement` has unit tests.
- [ ] Agreement on the practice items:
  - Taglish vs not: κ ≥ 0.7
  - sentiment: κ ≥ 0.6 on the four labels

  Otherwise, a guideline revision is logged in `CHANGELOG.md` and a second 30-item round is run.
- [ ] Per-task minutes are recorded for each annotator.
- [ ] Translation accept: κ ≥ 0.6 on Phase 3's first 50 drafts (tracked in Phase 3).

## Risks & open questions

* **`mixed` is the least reliable label.** Its boundary with `positive` and `negative` is where
  annotators disagree. The "any both → `mixed`" rule targets this; per-label agreement is reported.
* **κ with skewed labels.** About 60% of practice items are detector-Taglish, so raw agreement is
  reported next to κ.
* **Annotator backgrounds** (native Tagalog speakers? Cebuano speakers?) are needed for the datasheet.
