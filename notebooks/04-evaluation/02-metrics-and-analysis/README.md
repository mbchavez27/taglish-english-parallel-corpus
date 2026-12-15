# 04-evaluation / 02-metrics-and-analysis · Phase 6

**Spec:** [`docs/specs/phase-6-evaluation.md`](../../../docs/specs/phase-6-evaluation.md) · **Hardware:** local CPU + Colab T4 (COMET) · **Status:** not built

## Purpose

Turns the frozen annotations and system outputs into the paper's tables and figures: annotation reliability, Task 3 semantic quality and sentiment preservation, breakdowns by mixing level and sentiment carrier, significance tests, metric–human agreement and prompt robustness.

## Inputs

* `corpus/tagenpc-v2/` (`03-parallel-set`)
* `data/interim/task3/` (`01-translation`)
* `data/processed/output_eval_gold.csv` (`01-human-eval`)

## Outputs

* tables in `outputs/results/` and figures in `outputs/figures/`
* `data/interim/task3_scores/` (frozen model scores)

## Notebooks (planned)

| Notebook | What it does |
|---|---|
| `01-annotation-agreement.ipynb` | κ, α, raw agreement and control catch rates per phase |
| `02-task3-semantic-metrics.ipynb` | BLEU, chrF, COMET family, LaBSE |
| `03-task3-sentiment-preservation.ipynb` | sentiment preservation per system |
| `04-task3-breakdowns.ipynb` | by `mix_bin`, sentiment carrier and the mixed flag |
| `05-statistical-significance.ipynb` | paired tests with multiple-comparison correction |
| `06-metric-human-agreement.ipynb` | how well metrics track the `01-human-eval` judgements |
| `07-prompt-robustness.ipynb` | whether rankings survive a prompt change |

Every notebook follows the documentation rule in [`docs/specs/README.md`](../../../docs/specs/README.md):
a stage header, a markdown explanation before each code cell, a read-out after each result and a
closing summary. Paths come from `tagenpc.paths`.
