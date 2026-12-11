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
| Roadmap | [`docs/ROADMAP.md`](docs/ROADMAP.md) |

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
| Word-level LID training and v2 detection (seeded) | yes on one machine | outputs committed for diffing |
| Detection reliability (seeded bootstrap) | yes | SHA-256 |
| LaBSE / XLM-R alignment, benchmark | yes on one machine; last-digit float drift across CPUs | outputs committed for diffing |
| Gemma / Llama / Google translation | **no** (remote APIs) | frozen in `data/interim/`, SHA-256 |

The API notebooks are opt-in (`make api` lists them). Copy `.env.example` to `.env` to run them.

## Layout

```
corpus/                     released corpus (tagenpc.csv)
data/
  raw/                      immutable inputs: reviews + human annotations
  external/                 third-party data (PinoyBot word-level language labels)
  interim/                  frozen outputs of the API steps
  processed/                deterministic intermediates
notebooks/
  01-preprocessing/          clean → split → sentence pool; v1 rule-based Taglish detector
  02-language-identification/ 01 token annotation sheet · 02 word-level LID training (v2) · 03 v2 detection
  03-corpus-construction/    01 [API] Gemma proposals · 02 annotation batch · 03 adjudication → corpus
  04-baselines/              01 [API] Google Translate · 02 [API] Llama 3.3 70B
  05-evaluation/             01 detector reliability · 02 reference-free alignment · 03 MT benchmark · 04 detector comparison + ablation
src/tagenpc/                shared code: v1 + v2 detectors, features, gold loaders, stratified estimators
outputs/
  models/                   word-level LID model (rebuilt by `make lid`, not committed)
  results/                  tables (CSV) used in the paper
  figures/                  figures used in the paper
docs/                       datasheet, provenance, roadmap, annotation guidelines and codebooks
scripts/verify.py           checksum manifest check / update
web/                        interactive pipeline explainer (React/Vite; separate from the pipeline)
```

## Headline numbers

| | |
|---|---|
| Raw reviews → sentence pool | 71,978 → 62,366 unique sentences (5–25 words) |
| Detected Taglish | 49,139 (78.8%) |
| Detector precision / recall / F1 (taglish), v1 | 0.874 / 0.971 / 0.920 |
| Annotated → released | 2,500 → 2,184 (314 not Taglish, 2 unannotated) |
| Proposals accepted / corrected | 2,176 / 8 |

## Citation

TODO: add once published.

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Corpus text is derived from public Shopee reviews; the data licence
and redistribution terms are still to be decided (see the datasheet).
