# 04-evaluation / 02-metrics-and-analysis · Phase 6

**Spec:** [`SPEC.md`](SPEC.md) · **Hardware:** local CPU + Colab T4 (COMET) · **Status:** not built

## Purpose

Turns the frozen annotations and system outputs into the paper's tables and figures: annotation reliability, Task 3 semantic quality and sentiment preservation, breakdowns by mixing level and sentiment carrier, significance tests, metric–human agreement and prompt robustness.

## Inputs

* `corpus/tagenpc/` (`03-parallel-set`)
* `data/interim/task3/` (`01-translation`)
* `data/processed/output_eval_gold.csv` (`01-human-eval`)

## Outputs

* tables in `04-evaluation/02-metrics-and-analysis/results/` and figures in `04-evaluation/02-metrics-and-analysis/figures/`
* `data/interim/task3_scores/` (frozen model scores)

## Scripts (planned)

| Script | What it does |
|---|---|
| `annotation_agreement.py` | κ, α, raw agreement and control catch rates per phase |
| `task3_semantic_metrics.py` | BLEU, chrF, COMET family, LaBSE |
| `task3_sentiment_preservation.py` | sentiment preservation per system |
| `task3_breakdowns.py` | by `mix_bin`, source sentiment label and `has_mix`, with reweighted results |
| `statistical_significance.py` | paired tests with multiple-comparison correction |
| `metric_human_agreement.py` | how well metrics track the `01-human-eval` judgements |
| `prompt_robustness.py` | whether rankings survive a prompt change |

Every script follows the script documentation rule in [`PLAN.md`](../../PLAN.md): a module
docstring (stage, purpose, inputs, outputs, run command), one documented function per step, and a
printed run summary whose numbers go in this README's Results. Paths come from `tagenpc.paths`.
