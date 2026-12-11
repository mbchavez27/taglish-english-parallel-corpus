# Translation Validation Guidelines

The guidelines given to annotators A1–A3, as written on the `📖 Instructions` sheet of
`data/raw/annotations/translation_validation.xlsx`.

## Task

Validate 2,500 machine-proposed Taglish→English translations of Shopee product reviews
(proposals by Gemma 4 31B, `notebooks/03-corpus-construction/01-gemma-translation.ipynb`). Each annotator
works in their own sheet (`A1`, `A2`, `A3`).

## Columns

| Column | Instruction |
|---|---|
| `sentence` | Original Taglish sentence. Do not edit. |
| `english_translation` | Machine-proposed translation. Do not edit. |
| `tl_ratio`, `en_ratio` | Detector token ratios (0–1). Do not edit. |
| `is_correct` | TRUE if the translation is accurate and natural. FALSE if it is inaccurate, misleading or unnatural. |
| `corrected_translation` | Only when `is_correct` = FALSE: the correct English translation. |
| `not_taglish` | TRUE if the sentence is not genuine Taglish (purely English, purely Filipino, gibberish, spam). Otherwise leave blank. |
| `notes` | Optional: sarcasm, ambiguous slang, untranslatable terms, mixed meaning. |

## Annotator profile

Native or near-native Filipino speakers who are proficient in English and familiar with informal
Taglish (product-review and social-media register).

<!-- TODO(authors): add annotator count, background and compensation, plus whether all three labelled all rows independently. -->

## Agreement and adjudication

* Pairwise Cohen's κ on `is_correct`, over rows where both annotators gave a label and the row is not removed.
* A row is removed from the corpus if **any** annotator marks `not_taglish`.
* Final label: majority vote. Final translation: the proposal if accepted, otherwise the first
  correction in annotator order A1 → A2 → A3.

Implemented in `notebooks/03-corpus-construction/03-annotation-adjudication.ipynb`.

## Note on κ

Agreement is 99.7%, yet mean κ is only 0.57, because almost every proposal was accepted (2,176 of
2,184). With so little variation, κ is pulled down by a handful of disagreements: the prevalence
paradox (Feinstein & Cicchetti, 1990). Report raw agreement, and ideally PABAK or Gwet's AC1, next to κ.
