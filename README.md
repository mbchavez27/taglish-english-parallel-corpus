# TagEnPC: a Taglish–English Parallel Corpus

A **sentiment-labelled, human-verified Taglish–English parallel corpus** of e-commerce product
reviews (Shopee), with a reproducible construction pipeline and a four-task benchmark.
* [`PLAN.md`](PLAN.md): the cross-phase plan.
* Each sub-stage's `SPEC.md`: the plan for that phase.
* [`ROADMAP.md`](ROADMAP.md): open work and corrections.

> **Looking for the AILRIC 2026 version?** The 2,184-pair corpus published at AILRIC 2026, with its
> notebooks, data, results, datasheet and provenance, is at tag
> [`ailric-2026`](../../tree/ailric-2026). To rebuild it:
> `git checkout ailric-2026 && make setup && make reproduce`.

## Stages

The repository root is the pipeline. Each numbered stage folder holds its sub-stages, one per
phase, and **everything for a phase lives in its sub-stage folder**:
* `README.md` and `SPEC.md`
* notebooks and scripts
* `results/` and `figures/`
* annotator `batches/`

There is no collection stage, because the Shopee reviews were a provided dataset.

| Stage | Sub-stage | Phase | What it does | Status |
|---|---|---|---|---|
| [`01-preprocessing`](01-preprocessing/) | [`01-candidate-pool`](01-preprocessing/01-candidate-pool/) | [0](01-preprocessing/01-candidate-pool/SPEC.md) | clean → token language ID (detector v3) → k = 1 inclusion → CMI and mix bins | built (`oth_max` pending review) |
| [`02-corpus-construction`](02-corpus-construction/) | [`01-annotation-guidelines`](02-corpus-construction/01-annotation-guidelines/) | [1](02-corpus-construction/01-annotation-guidelines/SPEC.md) | annotation guidelines and a 50-item practice round | spec |
|  | [`02-detector-validation`](02-corpus-construction/02-detector-validation/) | [2](02-corpus-construction/02-detector-validation/SPEC.md) | detector precision and recall on a random human-judged sample | spec |
|  | [`03-parallel-set`](02-corpus-construction/03-parallel-set/) | [3](02-corpus-construction/03-parallel-set/SPEC.md) | 5,000 Qwen-drafted, human-verified translations with sentiment, then train/dev/test | spec |
| [`03-benchmark`](03-benchmark/) | [`01-translation`](03-benchmark/01-translation/) | [4](03-benchmark/01-translation/SPEC.md) | Task 3: Taglish→English with open MT systems and LLMs | spec |
|  | [`02-extra-tasks`](03-benchmark/02-extra-tasks/) | [7](03-benchmark/02-extra-tasks/SPEC.md) | Tasks 1, 2, 4 (optional) | spec |
| [`04-evaluation`](04-evaluation/) | [`01-human-eval`](04-evaluation/01-human-eval/) | [5](04-evaluation/01-human-eval/SPEC.md) | human adequacy and sentiment judgements of MT outputs | spec |
|  | [`02-metrics-and-analysis`](04-evaluation/02-metrics-and-analysis/) | [6](04-evaluation/02-metrics-and-analysis/SPEC.md) | the paper's tables: agreement, metrics, breakdowns, significance | spec |
| [`05-release`](05-release/) | none | [8](05-release/SPEC.md) | release and writing | spec |

## Layout

```
01-preprocessing/ … 05-release/   the pipeline stages (table above)
corpus/                 the release (from 02-corpus-construction/03-parallel-set)
data/
  raw/                  immutable inputs: shopee_reviews.xlsx, human annotations (v1 gold in annotations/v1/)
  external/             reference data from outside the pipeline (v1-reference/: AILRIC 2026 facts)
  interim/              frozen model outputs
  processed/            deterministic intermediates shared between stages
tagenpc/                shared Python package: paths, preprocessing, detector (v1/v2), gold loaders,
                        estimators, checksum verify
web/                    interactive pipeline explainer (React/Vite; separate from the pipeline)
PLAN.md  ROADMAP.md     the cross-phase plan; open work and corrections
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

TODO: add once published. For the AILRIC 2026 version, see tag `ailric-2026`.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). The corpus text is derived from public Shopee reviews. The data
licence and redistribution terms are still to be decided (`05-release`).
