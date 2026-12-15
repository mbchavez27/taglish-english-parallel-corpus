# Phase 7 · Tasks 1, 2 and 4 (Part B)

**Status:** draft · **Depends on:** 2 (detector gold), 3 (splits) · **Hardware:** Colab T4 + 3050 · **Human time:** none

## Goal

Extend the benchmark beyond MT:
- **Task 1:** Taglish identification against the Phase 2 gold
- **Task 2:** Taglish sentiment, with a fine-tuned XLM-R vs zero-shot LLMs
- **Task 4:** English→Taglish generation

This part is optional for submission. It strengthens the "benchmark" claim if time allows.

## Inputs

* `data/processed/detector_gold_v2.csv` (Phase 2)
* `corpus/tagenpc-v2/{train,dev,test}.csv` (Phase 3)
* The LLM GGUFs and manifest from Phase 4

## Outputs

| Path | Content |
|---|---|
| `outputs/models/xlmr-taglish-sentiment/` | the fine-tuned model (not committed; released on HF) |
| `data/interim/task1/*.jsonl`, `task2/*.jsonl`, `task4/*.jsonl` | frozen predictions / outputs, hashed |
| `outputs/results/task1_results.csv`, `task2_results.csv`, `task4_results.csv` | metrics |

## Notebooks (`notebooks/03-analysis/` and `04-evaluation/`)

**`03-analysis/03-task1-taglish-id`**
* Sentence-level Taglish vs not Taglish on the Phase 2 gold.
* Systems:
  * the frozen v3 rule detector (reference point), with v2 alongside it
  * GlotLID and fastText `lid.176` (token-level, then the sentence rule)
  * calamanCy as a stand-alone system, only if its pipeline exposes token-level language ID
    (v3 already uses its NER for the `NE` label, so that part is covered by the v3 row)
  * the Phase 4 LLMs, prompted zero-shot with the Phase 1 definition

**`03-analysis/04-task2-xlmr-finetune` (Colab T4)**
* Model: `xlm-roberta-base`, revision pinned.
* Fine-tuned on train (3,000), with early stopping on dev (500) macro F1.
* Settings:
  * label space = 3-way polarity (primary) and 5-point (secondary)
  * seed 42, lr 2e-5, batch 16, up to 10 epochs, fp16
  * the full config is written to the manifest
* Report the mean ± sd over 3 seeds (42, 43, 44) and release the seed-42 model.

**`03-analysis/05-task2-sentiment-llm`**
* Zero-shot polarity from the Phase 4 LLMs, using the Phase 1 sentiment definition in the prompt.
* Compared with:
  * XLM-R fine-tuned
  * the pinned cardiffnlp model (off the shelf)
  * the majority-class baseline

**`03-analysis/06-task4-en-to-taglish`**
* The gold English test sentences translated into Taglish by the LLMs and NLLB (`eng_Latn` →
  `tgl_Latn`).
* Scored with chrF++ against the gold Taglish, the CMI of the outputs (does the output actually
  code-switch?) and GlotLID language shares.
* Automatic metrics only.

**`04-evaluation/11-tasks-1-2-4-results`**
* Macro F1 and per-class P / R / F1, confusion matrices, and bootstrap CIs.
* Task 2 is reported against the human–human sentiment agreement (the ceiling).

## Acceptance criteria

- [ ] Every system has frozen predictions covering every gold item.
- [ ] XLM-R results are reported as the mean ± sd over 3 seeds, and the test set is evaluated
  exactly once per seed.
- [ ] Task 2 reports macro F1 and per-class scores, never accuracy alone.
- [ ] Phase 6's `06-task3-sentiment-preservation` is re-run with the fine-tuned XLM-R, and the
  change is noted.

## Risks & open questions

* **calamanCy language tags.** calamanCy is a Tagalog spaCy pipeline. Phase 0 already depends on
  it for NER (v3's `NE` label), and that is settled. What stays open is only whether it also
  exposes token-level language ID. If it does not, it is not a separate Task 1 system, and the
  paper says calamanCy is used inside v3 instead. Checked when Phase 0 adds the dependency.
* **Task 4 has no human evaluation.** Its claims stay limited to what the automatic metrics and
  CMI show.
