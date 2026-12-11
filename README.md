# TagEnPC: a Taglish–English Parallel Corpus

A machine-proposed, human-validated parallel corpus of **2,184 Taglish (Tagalog–English code-switched)
sentences and their English translations**, drawn from Shopee product reviews. The repository also
holds the full pipeline that builds the corpus and a benchmark that uses it as a Taglish→English MT
test set.

| | |
|---|---|
| Corpus file | [`corpus/tagenpc.csv`](corpus/tagenpc.csv) |
| Datasheet | [`docs/DATASHEET.md`](docs/DATASHEET.md) |
| Provenance | [`docs/PROVENANCE.md`](docs/PROVENANCE.md) |
| Revision tracker | [`docs/REVISION_PLAN.md`](docs/REVISION_PLAN.md) |

```csv
id,taglish,english,mt_proposal,validation,accept_votes,tl_ratio,en_ratio
```

`english` is the validated translation. `mt_proposal` is the Gemma 4 31B proposal the annotators saw,
and `validation` says whether they accepted or corrected it.

## Reproduce

Requires [uv](https://docs.astral.sh/uv/) and GNU Make. Python 3.11 is pinned and installed by uv.

```bash
make setup       # uv sync --frozen
make reproduce   # rebuild everything from data/raw + data/interim, then verify checksums
```

`make reproduce` makes no paid API calls. It regenerates the processed data, the corpus and every
table and figure, then `make verify` checks the data files against
[`checksums.sha256`](checksums.sha256). The alignment step downloads about 2.3 GB of pinned Hugging
Face models once, and takes a few minutes on a laptop CPU.

| Step | Deterministic? | Checked by |
|---|---|---|
| Preprocessing, batch selection, adjudication | yes | SHA-256 |
| Detection reliability (seeded bootstrap) | yes | SHA-256 |
| LaBSE / XLM-R alignment, benchmark | yes on one machine; last-digit float drift across CPUs | outputs committed for diffing |
| Gemma / Llama / Google translation | **no** (remote APIs) | frozen in `data/interim/`, SHA-256 |

The API notebooks are opt-in (`make api` lists them). Copy `.env.example` to `.env` to run them.

## Layout

```
corpus/                     released corpus (tagenpc.csv)
data/
  raw/                      immutable inputs: reviews + human annotations
  interim/                  frozen outputs of the API steps
  processed/                deterministic intermediates
notebooks/
  01-collection/            how the reviews were collected
  02-preprocessing/         01 detect Taglish · 02 [API] Gemma proposals · 03 annotation batch · 04 adjudication → corpus
  03-analysis/              01 [API] Google Translate baseline · 02 [API] Llama 3.3 70B baseline
  04-evaluation/            01 detector reliability · 02 reference-free alignment · 03 MT benchmark
outputs/
  results/                  tables (CSV) used in the paper
  figures/                  figures used in the paper
docs/                       datasheet, provenance, annotation guidelines and codebooks, revision plan
scripts/verify.py           checksum manifest check / update
web/                        interactive pipeline explainer (React/Vite; separate from the pipeline)
```

## Headline numbers

| | |
|---|---|
| Raw reviews → sentence pool | 71,978 → 62,366 unique sentences (5–25 words) |
| Detected Taglish | 49,139 (78.8%) |
| Detector precision / recall / F1 (taglish) | 0.874 / 0.971 / 0.920 |
| Annotated → released | 2,500 → 2,184 (314 not Taglish, 2 unannotated) |
| Proposals accepted / corrected | 2,176 / 8 |

## Citation

TODO: add once published.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Corpus text is derived from public Shopee reviews; the data licence
and redistribution terms are still to be decided (see the datasheet).
