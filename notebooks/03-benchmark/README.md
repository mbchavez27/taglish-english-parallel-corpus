# 03-benchmark · Benchmark

Runs MT systems and LLMs on the corpus. Task 3 (Taglish→English) is the core: NLLB and opus-mt, plus general LLMs vs their SEA-LION versions. Tasks 1, 2 and 4 are optional. Every output is frozen in `data/interim/` and hashed, so evaluation never calls a model.

**In:** `corpus/tagenpc-v2/` and the detector gold (from `02-corpus-construction`)  
**Out:** `data/interim/task{1,2,3,4}/` → `04-evaluation`

## Sub-stages

Run in order. Each sub-stage's `README.md` lists its notebooks, inputs and outputs.

| Sub-stage | Phase | What it does |
|---|---|---|
| [`01-translation`](01-translation/) | [4](../../docs/specs/phase-4-task3-translation.md) | Task 3 translations of the test set |
| [`02-extra-tasks`](02-extra-tasks/) | [7](../../docs/specs/phase-7-tasks-1-2-4.md) | Tasks 1, 2 and 4 (optional) |
