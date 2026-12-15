# Phase 8 · Release and writing

**Status:** draft · **Depends on:** 6 (and 7 if done) · **Hardware:** local · **Human time:** writing

## Goal

Release the corpus, models and code so the paper's results can be reproduced, and write the LRE
submission.

## Inputs

* Every frozen and processed artifact from Phases 0–7
* v1's `docs/DATASHEET.md` and `docs/PROVENANCE.md` (tag `ailric-2026`), as the starting point; `02-corpus-construction/01-annotation-guidelines/*`
* Issue #1 (provenance, permission, licence, PII)

## Outputs

| Destination | Content |
|---|---|
| Hugging Face dataset `tagenpc` (v2.0) | `train`, `dev`, `test` with human labels; the 45,890-sentence pool with silver sentiment and detector labels (`pool` config); the guidelines; a dataset card generated from `DATASHEET.md` |
| Hugging Face model `xlmr-taglish-sentiment` | the seed-42 fine-tuned model with a model card (data, metrics, limitations) |
| GitHub tag `v2.0-journal` | the exact code and frozen data behind the submitted numbers |
| Paper | the LRE manuscript (outside this repo, or in `paper/` if wanted) |

## Steps

**1. PII and terms**
* Drop `username` from everything released. The raw file stays private, or is released with
  `username` removed.
* Scan the released text for personal names, phone numbers, order or tracking numbers and
  addresses. Use regex plus a manual pass over the flagged items. Replace hits with `[NAME]` /
  `[NUMBER]` and record the count in the datasheet.
* Record the dataset provider, the terms of use, and Shopee's terms on redistributing review
  text. This closes issue #1.
* Choose the data licence: CC BY-NC-SA 4.0 is the usual choice for scraped reviews. Confirm it
  is compatible with the provider's terms.

**2. Dataset card and datasheet**
* Write the v2 `05-release/DATASHEET.md` and `05-release/PROVENANCE.md`, starting from v1's, and complete every
  `TODO(authors)`.
* Generate the HF dataset card from it.
* Include the guidelines, agreement figures, the controls' catch rates and the known limitations:
  * Qwen-seeded references
  * balanced test vs natural distribution
  * a single platform and domain

**3. Reproducibility check**
* Fresh clone, `uv sync --frozen`, `make reproduce`.
* Every CPU step regenerates, every frozen GPU/LLM output verifies against `checksums.sha256`, and
  `run_manifest.json` is complete.

**4. Paper**
* Structure:
  * introduction and motivation (the gap in Taglish parallel and sentiment resources)
  * related work: TweetTaglish (Herrera, Aich & Parde, LREC 2022); PHINC (Srivastava & Singh,
    W-NUT 2020); FiReCS; the v1/AILRIC paper
  * corpus construction: detector, validation, annotation and agreement
  * the four tasks
  * analysis
  * limitations and ethics
* Add a "what is new relative to v1/AILRIC" paragraph:
  * sentiment labels
  * class-balanced human test set
  * validated detector with an unbiased precision estimate
  * open-model benchmark
  * human MT evaluation
* Check LRE's style guide for voice, reference style and data-availability statement before
  drafting.

## Acceptance criteria

- [ ] No `username` and no unmasked PII in any released file. The scan counts are in the datasheet.
- [ ] Licence and provider terms are recorded, and issue #1 is closed.
- [ ] The HF dataset loads with `datasets.load_dataset`, and its split sizes match the paper.
- [ ] A fresh-clone `make reproduce` passes, and the tag `v2.0-journal` points to that commit.
- [ ] Every number in the paper traces to a file in some sub-stage's `results/`.

## Risks & open questions

* **Redistribution rights for review text.** If the provider's terms forbid redistributing it,
  release IDs plus a rebuild script instead of the text. Decide this before Phase 3 if possible,
  since it changes what "release" means.
* **What is AILRIC?** Confirm the exact citation of the v1 / AILRIC paper for the related-work
  and "what's new" sections.
