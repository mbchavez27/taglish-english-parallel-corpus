# 02-corpus-construction / 02-detector-validation · Phase 2

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + annotators · **Status:** built; waiting on
the controls, then the annotations

## Purpose

Measures the frozen detector's precision and recall on a stratified random sample of about 1,500 sentences that annotators judge as Taglish or not. This is step 5 of the pipeline and gives the paper an independent check of the detector, plus the gold for Task 1.

It runs in parallel with the Phase 1 practice round. Anything the practice round changes is applied afterwards (SPEC → After the practice round).

## Inputs

* `data/processed/candidate-pool.csv` (`01-candidate-pool`)
* `02-corpus-construction/01-annotation-guidelines/taglish_definition.md` (`01-annotation-guidelines`)
* `data/raw/annotations/keys/practice_key.csv`: the practice sentences are excluded. Sentences from earlier annotation rounds stay in, so the sample covers the whole pool (SPEC → Method).

## Outputs

* `data/raw/annotations/keys/detector_validation_key.csv` (hidden) and `batches/A{1,2}.xlsx`
* `data/processed/detector_gold.csv`
* detector precision, recall, F1, agreement, ablation, baseline and error tables in `results/`

## Scripts

| Script | What it does |
|---|---|
| `sample.py controls` | lists 240 likely-unambiguous control candidates in `data/raw/annotations/keys/detector_controls.csv`; someone who is **not** an annotator fills `control_answer` for at least 120 |
| `sample.py export` | draws the sample, plants the controls and the 15% overlap, writes the key and the blind workbooks, and asserts nothing leaks |
| `baselines.py` | GlotLID and fastText `lid.176` token labels for the sampled sentences, frozen in `data/interim/` (needs `uv sync --group baselines`) |
| `evaluate.py adjudicate` | agreement (κ, raw, PABAK, α), control catch rates, minutes, and the items to adjudicate |
| `evaluate.py score` | gold, then precision / recall / F1 with CIs, per-stratum rates, errors, ablation and baselines |

## Steps

1. `sample.py controls`, then the adjudicator labels the candidates.
2. `sample.py export`, then `make checksums`. Send `batches/A1.xlsx` and `A2.xlsx` to the annotators.
3. `baselines.py` (any time after export).
4. Put the filled workbooks, unchanged, in `data/raw/annotations/detector_validation/`, then run `evaluate.py adjudicate`.
5. The adjudicator fills `adjudicated_label` in `results/detector_disagreements.csv` and saves it as `data/raw/annotations/detector_validation/adjudication.csv`.
6. Run `evaluate.py score`. Optionally, the authors complete `error_type_final` in `results/detector_errors.csv`, save it as `data/raw/annotations/detector_validation/errors_tagged.csv`, and re-run `score`.

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.

## Results

Not yet. A dry run on simulated labels checked that the pipeline works end to end and gives the same results on two runs.
