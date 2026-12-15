# TagEnPC: a Taglish–English Parallel Corpus

TagEnPC v2 is being built in this repository. It is a **sentiment-labelled, human-verified
Taglish–English parallel corpus** of Shopee product reviews, with a four-task benchmark. The
plan, one spec per phase, is in [`docs/specs/`](docs/specs/README.md). Open work and corrections
are in [`docs/ROADMAP.md`](docs/ROADMAP.md).

> **Looking for v1?** The released 2,184-pair corpus, its notebooks, data, results, datasheet and
> provenance are at tag [`v1.0`](../../tree/v1.0). To rebuild it:
> `git checkout v1.0 && make setup && make reproduce`.

## Stages

Each stage is one notebook folder, numbered like its phase. Each folder's `README.md` describes
the stage's purpose, inputs, outputs and notebooks.

| Stage | Phase spec | What it does | Status |
|---|---|---|---|
| [`00-candidate-pool`](notebooks/00-candidate-pool) | [0](docs/specs/phase-0-candidate-pool.md) | clean → token language ID (detector v3) → k = 1 inclusion → CMI and mix bins | spec |
| [`01-annotation-practice`](notebooks/01-annotation-practice) | [1](docs/specs/phase-1-guidelines.md) | annotation guidelines and a 50-item practice round | spec |
| [`02-detector-validation`](notebooks/02-detector-validation) | [2](docs/specs/phase-2-detector-validation.md) | detector precision and recall on a random human-judged sample | spec |
| [`03-parallel-set`](notebooks/03-parallel-set) | [3](docs/specs/phase-3-parallel-sentiment-set.md) | 5,000 verified translations with sentiment, then train/dev/test | spec |
| [`04-translation`](notebooks/04-translation) | [4](docs/specs/phase-4-task3-translation.md) | Task 3: Taglish→English with open MT systems and LLMs | spec |
| [`05-human-eval`](notebooks/05-human-eval) | [5](docs/specs/phase-5-human-output-eval.md) | human adequacy and sentiment judgements of MT outputs | spec |
| [`06-evaluation`](notebooks/06-evaluation) | [6](docs/specs/phase-6-evaluation.md) | the paper's tables: agreement, metrics, breakdowns, significance | spec |
| [`07-extra-tasks`](notebooks/07-extra-tasks) | [7](docs/specs/phase-7-tasks-1-2-4.md) | Tasks 1, 2, 4 (optional) | spec |
| none | [8](docs/specs/phase-8-release-and-writing.md) | release and writing | spec |

## Layout

```
corpus/                 v2 release (from stage 03)
data/
  raw/                  immutable inputs: shopee_reviews.xlsx, human annotations (v1 gold in annotations/v1/)
  external/             reference data from outside the pipeline (v1-reference/)
  interim/              frozen model outputs
  processed/            deterministic intermediates
notebooks/NN-stage/     one folder per stage (see the table above)
src/tagenpc/            shared code: paths, preprocessing, detector (v1/v2), gold loaders, estimators
outputs/results/        tables (CSV)
outputs/figures/        figures
docs/specs/             per-phase specs (the plan)
docs/annotation/v1/     v1 guidelines and codebook, the starting point for Phase 1
scripts/verify.py       checksum check / update
web/                    interactive pipeline explainer (React/Vite; separate from the pipeline)
```

## Reproduce

Requires [uv](https://docs.astral.sh/uv/) and GNU Make. Python 3.11 is pinned and installed by uv.

```bash
make setup       # uv sync --frozen
make reproduce   # run every built stage's deterministic notebooks in order, then verify checksums
make verify      # only check data/ and corpus/ against checksums.sha256
```

* Every random step uses `SEED = 42`, and every generator uses greedy decoding.
* GPU and LLM outputs are frozen in `data/interim/` and hashed, so `make reproduce` never calls a
  model or an API.

## Citation

TODO: add once published. v1: see tag `v1.0`.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). The corpus text is derived from public Shopee reviews. The data
licence and redistribution terms are still to be decided (Phase 8).
