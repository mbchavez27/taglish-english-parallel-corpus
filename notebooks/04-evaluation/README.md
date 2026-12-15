# 04-evaluation · Evaluation

Judges the benchmark outputs and produces the paper's tables and figures. Humans rate adequacy and sentiment preservation for three systems. The automatic metrics, breakdowns by mixing level and sentiment carrier, and significance tests are then checked against those judgements.

**In:** `corpus/tagenpc-v2/`, `data/interim/task3/` and the annotations  
**Out:** tables in `outputs/results/`, figures in `outputs/figures/` → the paper (Phase 8)

## Sub-stages

Run in order. Each sub-stage's `README.md` lists its notebooks, inputs and outputs.

| Sub-stage | Phase | What it does |
|---|---|---|
| [`01-human-eval`](01-human-eval/) | [5](../../docs/specs/phase-5-human-output-eval.md) | blind human judgements of three systems' outputs |
| [`02-metrics-and-analysis`](02-metrics-and-analysis/) | [6](../../docs/specs/phase-6-evaluation.md) | agreement, metrics, breakdowns, significance, robustness |
