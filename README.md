# TagEnPC: a Taglish–English Parallel Corpus

A Taglish corpus, a Taglish–English parallel corpus and a meaning-and-sentiment preservation
benchmark, built from e-commerce product reviews (Shopee) with a reproducible pipeline. The question
it answers: **when MT systems and LLMs translate Taglish into English, do they keep both the meaning
and the sentiment?**

1. **A Taglish corpus:** 45,897 Taglish sentences, labelled by a rule-based detector (**silver**;
   its precision and recall are measured on a random human-validated sample), with silver word-level
   language labels and code-mixing scores.
2. **A Taglish–English parallel corpus:** about 5,000 **gold** pairs, each with a human-verified
   English translation and a human sentiment label on the Taglish (`positive` / `negative` /
   `neutral` / `mixed`, the label set of SentiTaglish).
3. **A preservation benchmark:** a frozen test set and scripts that measure whether MT systems and
   LLMs keep the **meaning** and the **sentiment** when translating Taglish into English, by
   sentiment class, mixing level and mixed words (Tagalog affixes on English roots, `nag-order`).

* [`PLAN.md`](PLAN.md): the cross-phase plan.
* Each sub-stage's `SPEC.md`: the plan for that phase.
* [`ROADMAP.md`](ROADMAP.md): open work and known limitations.

> **Earlier version.** An earlier 2,184-pair corpus built from the same reviews is at tag
> [`ailric-2026`](../../tree/ailric-2026).

## Stages

The repository root is the pipeline. Each numbered stage folder holds its sub-stages, one per
phase, and **everything for a phase lives in its sub-stage folder**:
* `README.md` and `SPEC.md`
* its scripts
* `results/` and `figures/`
* annotator `batches/`

There is no collection stage, because the Shopee reviews were a provided dataset.

| Stage | Sub-stage | Phase | What it does | Status |
|---|---|---|---|---|
| [`01-preprocessing`](01-preprocessing/) | [`01-candidate-pool`](01-preprocessing/01-candidate-pool/) | [0](01-preprocessing/01-candidate-pool/SPEC.md) | clean → token language ID → k = 1 inclusion → CMI and mix bins | built |
| [`02-corpus-construction`](02-corpus-construction/) | [`01-annotation-guidelines`](02-corpus-construction/01-annotation-guidelines/) | [1](02-corpus-construction/01-annotation-guidelines/SPEC.md) | annotation guidelines and a 50-item practice round | spec |
|  | [`02-detector-validation`](02-corpus-construction/02-detector-validation/) | [2](02-corpus-construction/02-detector-validation/SPEC.md) | detector precision and recall on a random human-judged sample | built; awaiting annotation |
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
  raw/                  immutable inputs: shopee_reviews.xlsx, human annotations (local only)
  external/             reference data from outside the pipeline
  interim/              frozen model outputs
  processed/            deterministic intermediates shared between stages
tagenpc/                shared Python package: paths, preprocessing, detector, CMI, annotation
                        loaders, estimators, checksum verify, tests
web/                    interactive pipeline explainer (React/Vite; separate from the pipeline)
PLAN.md  ROADMAP.md     the cross-phase plan; open work and limitations
```

## Reproduce

Requires [uv](https://docs.astral.sh/uv/) and GNU Make. Python 3.11 is pinned and installed by uv.

**Data is not in this repository.** The Shopee reviews are not redistributed, so `data/` and
`corpus/` hold only placeholders here. Put `shopee_reviews.xlsx` in `data/raw/` to run the pipeline;
`make verify` then checks every file against the hashes in `checksums.sha256`.

### Getting the data (co-authors)

The data lives in the authors' private shared folder, not on GitHub. Copy what can't be regenerated;
the scripts rebuild the rest.

| Copy from the shared folder | Why |
|---|---|
| `data/raw/shopee_reviews.xlsx` | the only input to the pipeline |
| `data/raw/annotations/prior/` | earlier human annotations; sampling excludes these sentences |
| `data/raw/annotations/<phase>/` | filled annotation workbooks, as each phase collects them |
| `data/interim/` | frozen model outputs, once later phases produce them |

Everything else regenerates: `make run` rebuilds `data/processed/`, and each export script rebuilds
its answer key and `batches/` from a fixed seed.

```bash
git clone <this repo> && cd taglish-english-parallel-corpus
make setup
# copy the shared data/raw/ (and data/interim/) into this folder
make reproduce   # rebuilds the rest, then checks every file against checksums.sha256
```

Run `make reproduce`, not `make verify` alone: verify reports the pool as missing until it is rebuilt.
When you add data to the shared folder, also commit the updated `checksums.sha256` (`make checksums`).

```bash
make setup       # uv sync --frozen
make reproduce   # run the tests and every built stage's deterministic scripts in order, then verify checksums
make verify      # only check data/ and corpus/ against checksums.sha256
```

* Every random step uses `SEED = 42`, and every generator uses greedy decoding.
* GPU and LLM outputs are frozen in `data/interim/` and hashed, so `make reproduce` never calls a
  model or an API.

## Citation

TODO: add once published.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). The corpus text is derived from public Shopee reviews. The data
licence and redistribution terms are still to be decided (`05-release`).
