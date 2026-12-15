# Phase 0 · Repo evolution

**Status:** draft · **Depends on:** none · **Hardware:** local · **Human time:** none

## Goal

Prepare the repository for v2 without losing v1:
- freeze v1 behind a tag and its own make target
- build the v2 candidate pool: extra cleaning, detector v3 (token labels `TL`, `EN`, `MIX`, `NE`,
  `OTH`, `UNIV`) and the mixing description (CMI, switch points, mix bins). These are steps 1–4 of
  the pipeline in `README.md`.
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
| `data/processed/candidate-pool.csv` | v2 pool: `sentence_id`, `review_id`, `sentence`, `v3_label`, token counts per label, `cmi`, `switch_points`, `mix_bin`, `dominant_lang` | yes |
| `outputs/results/pipeline_flow.csv` | step, items in, items removed, reason (the paper's flow table) | yes |
| `outputs/results/inclusion_sensitivity.csv` | v3-Taglish counts at k = 1, 2, 3 and under the ≥ 20%-each ratio rule, plus precision on v1's gold (indicative) | yes |
| `src/tagenpc/cmi.py`, `checkpointing.py`, `manifest.py` | new shared modules | n/a |
| `src/tagenpc/detector.py` | gains `tag_tokens_v3`, `detect_v3` | n/a |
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
* **`01-preprocessing/01-preprocessing`** stays as it is. `taglish-sentences.csv`,
  `excluded-sentences.csv` and `sentence-pool.csv` stay byte-identical, because they belong to v1.
* **New `01-preprocessing/02-candidate-pool.ipynb`** builds the v2 pool from the raw reviews. It
  logs every removal to `pipeline_flow.csv`.
  * **Cleaning:**
    * Reuse v1's `clean_text`.
    * Also strip the `Product quality` (40 reviews) and `Design` (7) template labels, which v1
      misses.
    * Keep v1's sentence split, 5–25-word filter and exact dedup.
    * Then drop near-duplicates by a normalized key (lowercase, letters and spaces only). About
      887 sentences (1.4%) of v1's pool are near-duplicates, so MinHash isn't needed.
  * **LID copy:** a lowercased copy with URLs, numbers, prices (`₱`, `3pcs`) and emoji replaced by
    a mask token. The original text is kept for translation.
  * **IDs:** `sentence_id = f"s-{i:05d}"` and `review_id = f"r-{j:05d}"`, numbered in pool order.
    They are new numbers and are not shared with v1's `sent_index`.
  * **Outputs:** `v3_label`, per-label token counts, `cmi`, `switch_points`, `mix_bin` and `dominant_lang`.
* **`src/tagenpc/detector.py`: detector v3.**
  * **`tag_tokens_v3(sentence) -> list[(token, label)]`:**
    * Start from `tag_tokens_v1` with the v2 lexicons. Then apply these rules, earliest first:
      1. **`UNIV`:** numbers, symbols and mask tokens.
      2. **`NE`:** calamanCy NER spans (brands, shops, products), plus a short brand list.
      3. **`MIX`:** a Tagalog affix (`nag-`, `mag-`, `i-`, `na-`, `pa-`, …, with or without the
         hyphen) on a root that the English lexicon or `langid` calls English (`nag-order`,
         `i-send`).
      4. **`OTH`:** a short documented Cebuano/Bisaya function-word list (`kaayo`, `dili`, `ug`,
         `lami`, …) and tokens no tier labelled.
    * The rest keep `TL` or `EN`.
    * **Loanwords** count as `EN`, as in v2. Add `item` and `sale`, which are in no lexicon today.
  * **`detect_v3(sentence, k=1, oth_max=…) -> str`:**
    * `n_tl = TL + MIX` and `n_en = EN + MIX`.
    * The label is `other_lang` if the `OTH` share of labelled tokens is above `oth_max`.
    * Otherwise it is `taglish` if `min(n_tl, n_en) ≥ k`, and `pure_tl`, `pure_en` or
      `undetermined` if not.
    * `k` stays 1. It is a parameter only for the sensitivity table.
  * `detect_v2` and `tag_tokens_v1` stay unchanged, for v1, v2 and the ablations.
* **`src/tagenpc/cmi.py`:**
  * `cmi(tags) -> float`, the code-mixing index of Das & Gambäck (2014):
    `100 × (1 − max(n_tl, n_en) / (n − u))`, where `u` counts tokens that are not `TL`, `EN` or
    `MIX`. It is 0 when `n = u`.
  * `switch_points(tags) -> int`: the number of adjacent `TL`↔`EN` changes, ignoring `NE`, `UNIV`
    and `OTH`. A `MIX` token counts as one switch.
  * `mix_bin(cmi) -> str`: fixed cut points, not terciles. `low` is CMI < 20 (insertional),
    `mid` is 20 ≤ CMI < 40 (dominant) and `high` is CMI ≥ 40 (balanced). The bins are
    half-open, so no value falls in two bins. Bin sizes are written to the flow table.
  * `dominant_lang(tags) -> str`: `tl`, `en` or `tie`, from `n_tl` and `n_en`. Without MIX
    tokens, CMI = 100 × the minority language's share. With MIX, it is approximate.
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
- [ ] Two runs give the same hash for `candidate-pool.csv`.
- [ ] `sentence_id` and `review_id` are unique where they must be.
- [ ] `pipeline_flow.csv` accounts for every raw review: items in − items removed = items out, at
  every step.
- [ ] `tag_tokens_v3` and `detect_v3` pass unit checks on hand examples, at least one per label:
  - 'Nag-order ako ng shoes' → `MIX` on `Nag-order`, sentence `taglish`
  - 'Ang ganda ng quality' → `taglish` at k = 1
  - a brand name → `NE`
  - '3pcs ₱199' → `UNIV`
  - a Cebuano sentence → `other_lang`
- [ ] `inclusion_sensitivity.csv` reports counts at k = 1, 2 and 3 and under the ≥ 20%-each
  ratio rule. On v2 tags the k counts were
  45,890, 36,330 and 25,647.
- [ ] `oth_max` is chosen by inspecting 50 high-`OTH` sentences and is recorded with its reason.
- [ ] `cmi` passes unit checks on hand examples:
  - all-Tagalog → 0
  - one switch in a 4-token sentence → 25
  - an even split → 50
  - one English token in five → 20, which `mix_bin` puts in `mid`
- [ ] Kill a `JsonlCheckpoint` run mid-write and resume it. The final file has no duplicate
  `sentence_id`.
- [ ] `requirements.txt` installs on a fresh Colab runtime, checked by hand once.
- [ ] `02-candidate-pool.ipynb` meets the notebook documentation rule in `README.md`:
  - a stage header
  - a markdown explanation before every code cell
  - a read-out after every count or table
  - a closing summary

  Its sections follow pipeline steps 1–4: cleaning, token LID, inclusion and describing the mixing.

## Risks & open questions

* **calamanCy NER coverage.** It is trained on news and Wikipedia text, so it will miss many
  Shopee brands. The short brand list covers the most frequent ones (taken from the top
  capitalized tokens). NE errors are counted in Phase 2's error breakdown.
* **MIX false positives.** Tagalog words that start like an affix (`mahal`, `pagod`) must not
  become `MIX`. The root must pass the English check, and the unit tests include such words.
* **The pool changes.** v3 and the extra cleaning give a different pool size than v2's 45,890.
  Phase 2's stratum sizes are recomputed from `candidate-pool.csv`.
* **Unequal mix bins.** The fixed 20/40 cut points will likely give a large `low` bin and a small
  `high` bin. Phase 0 reports each bin's size, and Phase 3 uses its neighbouring-bin fallback.

* **Is moving the v1 notebooks worth it?** The alternative is to leave them in place and add
  `notebooks/v2/`. Moving keeps `main` focused on v2, while the tag already preserves v1.
* **Pinning `llama-cpp-python`.** CUDA builds differ between Colab and local machines. Pin the
  version, and record the build flags in the manifest.
