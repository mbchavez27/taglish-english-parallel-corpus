# Phase 0 · Repo evolution

**Status:** draft · **Depends on:** none · **Hardware:** local · **Human time:** none

## Goal

Prepare the repository for v2 without losing v1:
- freeze v1 behind a tag and its own make target
- add the shared code every later phase needs (stable IDs, a code-mixing index, resume-safe
  generation and a run manifest)
- add the v2 dependencies

## Inputs

* The current `main`. That is the v1 pipeline: `notebooks/01-…04-*`, `corpus/tagenpc.csv`,
  `checksums.sha256` (19 files).
* `src/tagenpc/detector.py`, `gold.py`, `evaluation.py`.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| git tag `v1.0` | the exact state the v1 paper used | n/a |
| `notebooks/v1/…` | v1-only notebooks, moved, with paths unchanged inside them | n/a |
| `corpus/v1/tagenpc.csv` | v1 corpus (moved) | yes |
| `data/processed/sentence-pool.csv` | gains `sentence_id`, `review_id`, `cmi` | yes |
| `src/tagenpc/cmi.py`, `checkpointing.py`, `manifest.py` | new shared modules | n/a |
| `outputs/results/run_manifest.json` | empty schema, filled by later phases | no |
| `Makefile` | `reproduce-v1`, `reproduce` (v2), `requirements` | n/a |
| `requirements.txt` | `uv pip compile` output, for Colab and Kaggle | n/a |
| `.env.example` | adds `HF_TOKEN` | n/a |
| `data/raw/annotations/keys/`, `docs/annotation/batches/` | empty folders with README notes | n/a |

## Notebooks & code

* **Move to `notebooks/v1/`:**
  * `02-corpus-construction/01-gemma-translation`, `02-annotation-batch`, `03-annotation-adjudication`
  * `03-baselines/*`
  * `04-evaluation/02-alignment-metrics`, `03-benchmark`

  `01-preprocessing`, `04-evaluation/01-detection-reliability` and `04-detector-ablation` stay
  where they are: v2 builds on them.
* **Remove the unused batch-2 code:**
  * Gemma's `RUN = "batch2"` switch
  * the batch-2 cells in `02-annotation-batch`
  * `annotation_batch_2_candidates.csv`

  Phase 2 replaces it.
* **`01-preprocessing`:**
  * Add `sentence_id = f"s-{sent_index:05d}"`, `review_id = f"r-{source_review_id:05d}"` and `cmi`
    to `sentence-pool.csv`.
  * `taglish-sentences.csv` and `excluded-sentences.csv` stay byte-identical. They belong to v1.
* **`src/tagenpc/cmi.py`:**
  * `cmi(tags) -> float`, the code-mixing index of Das & Gambäck (2014):
    `100 × (1 − max(n_tl, n_en) / (n − u))`, where `u` is the number of untagged tokens. It is 0
    when `n = u`.
  * Tags come from `tag_tokens_v1` with the v2 lexicons (`TAGALOG_LEXICON_V2`, `ENGLISH_LEXICON_V2`).
* **`src/tagenpc/checkpointing.py`:**
  * `JsonlCheckpoint(path, key="sentence_id")` with `.done_ids()` and `.append(records, every=50)`.
  * Each flush uses fsync. Duplicates are skipped on resume.
  * `sync_to(dir)` copies the file to a mounted Drive or Kaggle folder.
* **`src/tagenpc/manifest.py`:**
  * `record_run(step, models: dict, params: dict)` merges into `run_manifest.json`.
  * Each model entry holds the id, the HF revision or GGUF SHA-256, and `transformers`/`torch`/
    `llama_cpp` versions. Params cover seed, decoding and prompt id.
* **`scripts/verify.py`:** track `corpus/v1/**` and `corpus/tagenpc-v2/**`, plus
  `data/interim/**/*.jsonl`.

## Method

* Tag `v1.0` on the current `main` *before* any move.
* Moves use `git mv`. Notebooks find the repo root through `pyproject.toml`, so their paths keep
  working.
* `make reproduce-v1` runs the v1 chain from `notebooks/v1/` and checks the v1 hashes.
* Add the dependencies with `uv add`:
  * `calamancy`, `unbabel-comet`, `ctranslate2`, `llama-cpp-python`, `krippendorff`, `statsmodels`,
    `datasets`
  * plus `fasttext-wheel` for the GlotLID and fastText language-ID baselines

  Heavy GPU-only packages go in an optional dependency group, `gpu`, so the local CPU install stays
  light.

## Human work

None.

## Acceptance criteria

- [ ] Tag `v1.0` exists and points to the pre-move commit.
- [ ] `make reproduce-v1` passes, and every v1 checksum matches.
- [ ] `make reproduce` passes on the moved layout.
- [ ] Two runs give the same hash for `sentence-pool.csv`.
- [ ] `sentence_id` and `review_id` are unique where they must be.
- [ ] `cmi` passes unit checks on hand examples:
  - all-Tagalog → 0
  - one switch in a 4-token sentence → 25
  - an even split → 50
- [ ] Kill a `JsonlCheckpoint` run mid-write and resume it. The final file has no duplicate
  `sentence_id`.
- [ ] `requirements.txt` installs on a fresh Colab runtime, checked by hand once.

## Risks & open questions

* **Is moving the v1 notebooks worth it?** The alternative is to leave them in place and add
  `notebooks/v2/`. Moving keeps `main` focused on v2, while the tag already preserves v1.
* **Pinning `llama-cpp-python`.** CUDA builds differ between Colab and local machines. Pin the
  version, and record the build flags in the manifest.
