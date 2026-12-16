# 02-corpus-construction / 01-annotation-guidelines · Phase 1

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + annotators · **Status:** built; waiting on the practice annotations

## Purpose

Writes the three annotation guidelines every later phase uses (Taglish definition, sentiment, translation checklist) and tests them on a 50-item practice round, so the rules are explicit and measured before any real batch goes out.

## Inputs

* `data/processed/candidate-pool.csv` (`01-candidate-pool`)
* `02-corpus-construction/01-annotation-guidelines/prior/` (earlier codebook and translation guidelines, the starting point)

## Outputs

* `02-corpus-construction/01-annotation-guidelines/{taglish_definition,sentiment_guidelines,translation_checklist}.md`
* `02-corpus-construction/01-annotation-guidelines/batches/`
* `02-corpus-construction/01-annotation-guidelines/results/practice_agreement.csv`

## Scripts

| Script | What it does |
|---|---|
| `practice_round.py export` | draws 50 stratified pool items, writes the hidden key and one blind workbook per annotator (`batches/`) |
| `practice_round.py score` | reads the filled workbooks, scores agreement, lists disagreements and minutes |

```bash
uv run python 02-corpus-construction/01-annotation-guidelines/practice_round.py export
# annotators fill batches/practice_A1.xlsx and practice_A2.xlsx (A3 optional);
# save the filled files unchanged in data/raw/annotations/practice/
uv run python 02-corpus-construction/01-annotation-guidelines/practice_round.py score
```

## Guidelines

* [`taglish_definition.md`](taglish_definition.md): five labels (`taglish`, `pure_en`, `pure_tl`,
  `other_lang`, `unclear`); only `taglish` is kept, and any Cebuano word means `other_lang`.
* [`sentiment_guidelines.md`](sentiment_guidelines.md): one label, `positive` / `negative` /
  `neutral` / `mixed` (SentiTaglish's label set, per sentence).
* [`translation_checklist.md`](translation_checklist.md): piloted on Phase 3's first 50 drafts.
* [`CHANGELOG.md`](CHANGELOG.md): every revision and why.

## Results

Waiting on the practice annotations. Gates: Taglish κ ≥ 0.7, sentiment κ ≥ 0.6.

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
