# Phase 0 · Candidate pool

**Status:** draft · **Depends on:** none · **Hardware:** local · **Human time:** none ·
**Stage folder:** `notebooks/01-preprocessing/01-candidate-pool/`

## Goal

Build the v2 candidate pool, which is steps 1–4 of the pipeline in `README.md`:
- extra cleaning
- detector v3 (token labels `TL`, `EN`, `MIX`, `NE`, `OTH`, `UNIV`)
- the mixing description (CMI, switch points, mix bins)

Also add the shared code every later phase needs (stable IDs, a code-mixing index, resume-safe
generation and a run manifest) and the v2 dependencies.

**Already done by the repository reorganization (2026-12-16):**
- v1 is frozen at tag `v1.0` and removed from `main`.
- The batch-2 code is gone.
- The API-only dependencies are removed.
- The stage folders exist.
- `clean_text` and the v1 sentence split and filter are in `src/tagenpc/preprocessing.py`, and they
  were checked to reproduce v1's 62,366-sentence pool exactly.
- `src/tagenpc/paths.py` holds the repository paths.

## Inputs

* `data/raw/shopee_reviews.xlsx`.
* `src/tagenpc/preprocessing.py`, `detector.py` (v1/v2 tagger), `gold.py` (v1 gold in
  `data/raw/annotations/v1/`) and `evaluation.py`.
* `data/external/v1-reference/stratum_sizes.csv`: v1 pool sizes by v1/v2 label, used to weight
  the indicative precision on v1's gold.

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `data/processed/candidate-pool.csv` | v2 pool: `sentence_id`, `review_id`, `sentence`, `v3_label`, token counts per label, `cmi`, `switch_points`, `mix_bin`, `dominant_lang` | yes |
| `outputs/results/pipeline_flow.csv` | step, items in, items removed, reason (the paper's flow table) | yes |
| `outputs/results/inclusion_sensitivity.csv` | v3-Taglish counts at k = 1, 2, 3 and under the ≥ 20%-each ratio rule, plus precision on v1's gold (indicative) | yes |
| `src/tagenpc/cmi.py`, `checkpointing.py`, `manifest.py` | new shared modules | n/a |
| `src/tagenpc/detector.py` | gains `tag_tokens_v3`, `detect_v3` | n/a |
| `outputs/results/run_manifest.json` | empty schema, filled by later phases | no |
| `Makefile` | the stage-00 notebook added to `reproduce`; a `requirements` target | n/a |
| `requirements.txt` | `uv pip compile` output, for Colab and Kaggle | n/a |
| `data/raw/annotations/keys/`, `docs/annotation/batches/` | empty folders with README notes | n/a |

## Notebooks & code

* **New `notebooks/01-preprocessing/01-candidate-pool/01-candidate-pool.ipynb`** builds the v2 pool from the raw
  reviews. It logs every removal to `pipeline_flow.csv`.
  * **Cleaning:**
    * Reuse `tagenpc.preprocessing` (`clean_reviews`, `split_sentences`, `filter_sentences`).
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
* **`scripts/verify.py`:** already tracks `data/**` and `corpus/**`. Add the hashed result tables
  as they appear.

## Method

* Notebooks import their paths from `tagenpc.paths`, and never rebuild the repo root themselves.
* Add the dependencies with `uv add`:
  * `calamancy`, `unbabel-comet`, `ctranslate2`, `llama-cpp-python`, `krippendorff`, `statsmodels`,
    `datasets`
  * plus `fasttext-wheel` for the GlotLID and fastText language-ID baselines

  Heavy GPU-only packages go in an optional dependency group, `gpu`, so the local CPU install stays
  light.

## Human work

None.

## Acceptance criteria

- [x] Tag `v1.0` exists and points to the last v1 commit (`1f6e5a9`).
- [ ] `make reproduce` runs the stage-00 notebook and passes `make verify`.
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
- [ ] `01-candidate-pool.ipynb` meets the notebook documentation rule in `README.md`:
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

* **Pinning `llama-cpp-python`.** CUDA builds differ between Colab and local machines. Pin the
  version, and record the build flags in the manifest.
