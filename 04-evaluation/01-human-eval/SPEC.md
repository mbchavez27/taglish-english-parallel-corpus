# Phase 5 · Human evaluation of MT outputs

**Status:** draft · **Depends on:** 4 · **Hardware:** local · **Human time:** 60–80 h

## Goal

Collect human judgements of translation adequacy and sentiment preservation for three
representative systems. These judgements are the primary Task 3 result, and the yardstick for
checking the automatic metrics (Phase 6). They also give the independent human
evaluation that automatic metrics alone cannot.

## Inputs

* `corpus/tagenpc/test.csv`: source sentences, the gold English and gold `sentiment`.
* `data/interim/task3/{nllb-1.3B, llama-3.1-8b__p1, llama-sea-lion-v3-8b__p1}.jsonl`.
* `02-corpus-construction/01-annotation-guidelines/translation_checklist.md` and `sentiment_guidelines.md` (Phase 1).

## Outputs

| Path | Content | Hashed |
|---|---|---|
| `data/raw/annotations/keys/output_eval_key.csv` | `item_id` → (`sentence_id`, `system`), control answers | yes |
| `04-evaluation/01-human-eval/batches/batch_XX/A{n}.xlsx` | blind sheets: `item_id`, `taglish`, `output`, blank judgement columns | yes |
| `data/raw/annotations/output_eval/…` | filled sheets (raw) | yes |
| `data/processed/output_eval_gold.csv` | adjudicated judgements per (`sentence_id`, `system`) | yes |

**Judgement columns:**
* `accept` (1 / 0)
* `reason`
* `severity` (minor / major / critical)
* `output_sentiment` (`positive` / `negative` / `neutral` / `mixed`)

## Scripts & code

* **`04-evaluation/01-human-eval/output_eval_batches.py`:**
  * Builds the 4,500 items, shuffles them (seed 42), hides the system names, and plants controls.
  * Exports batches of 300 and asserts that no key leaks.
* **`04-evaluation/01-human-eval/output_eval_merge.py`:** imports and adjudicates the
  judgements.

## Method

**Items.**
* 1,500 test items × 3 systems (NLLB 1.3B, Llama 3.1 8B with `p1`, Llama-SEA-LION-v3-8B with
  `p1`) = 4,500.
* One item = one source + one system output. The reference is **not shown**: the judgement is
  against the source, so a Qwen-seeded reference cannot bias it.

**Blinding.**
* The system identity is hidden, and items are shuffled across systems.
* One annotator never sees two outputs of the same source back to back.

**Controls.**
* About 3% of items, with known-bad outputs.
* Each control is a gold reference with a planted meaning error or flipped sentiment.

**Overlap and adjudication.**
* 15% double-annotated.
* The adjudicator resolves accept/reject and sentiment conflicts on that overlap.

**Judgement.**
* **Accept** means the output conveys the source meaning and sentiment with at most minor
  fluency issues.
* **Reject** needs a reason and a severity.
* `output_sentiment` is labelled from the output alone, with the same four labels as the source
  (`sentiment_guidelines.md`). Sentiment preservation = the output label matches the source gold;
  annotators never answer a "was it preserved?" question.

## Human work

* 4,500 + about 135 controls + about 675 overlap ≈ 5,300 judgements.
* At about 45 s each, that is about 66 h.
* Plus about 6 h of adjudication.

## Acceptance criteria

- [ ] Every (`sentence_id`, `system`) pair has an adjudicated judgement.
- [ ] Control catch rate ≥ 90% per annotator.
- [ ] Agreement on the overlap is reported: κ for accept and sentiment, weighted κ for
  severity, and α.
- [ ] No sheet contains a system name or a key column (asserted).

## Risks & open questions

* **Choice of three systems.** The three are the best seq2seq system plus the main LLM pair. If
  Phase 6's automatic metrics show a very different ranking, consider swapping in the top Gemma
  system before annotation starts. This is decided at review.
* **Annotator fatigue at 4,500 items.** Use batches of 300 with a per-batch control check.
* **If time forces a trim** (e.g. 500 sources × 3 systems), keep the sources balanced by sentiment
  class and `mix_bin`, and keep `MIX` items in proportion, so per-class preservation stays
  reportable.
