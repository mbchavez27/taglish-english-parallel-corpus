# Sentiment guidelines

**Used in:** the practice round (Phase 1) and the parallel set (Phase 3). **Version:** 1.0 (draft,
2026-12-16). Changes are logged in [`CHANGELOG.md`](CHANGELOG.md).

## The task

For each sentence, give three fields. Judge **the sentence alone**, not the whole review you imagine
it came from, and judge the **writer's** sentiment toward the purchase (product, seller, delivery).

### `sentiment_5`: how the writer feels

| Score | Label | Typical signals |
|---|---|---|
| 1 | very negative | strong complaint, anger, warning others away ("scam", "sayang pera", "never again") |
| 2 | negative | disappointment or a clear problem, without strong emotion ("manipis", "medyo sira") |
| 3 | neutral | a fact with no evaluation ("dumating na", "received the item"), or positive and negative that truly cancel out |
| 4 | positive | satisfied, recommends, thanks ("maganda", "nice quality", "thank you seller") |
| 5 | very positive | strong praise or excitement ("sobrang ganda", "super sulit", "highly recommended", many `!`) |

4 vs 5: choose 5 only when the wording is clearly intensified (`sobrang`, `super`, `napaka-`,
`highly`, repeated words, many `!`). A plain "thank you seller" is 4.

### `carrier`: which language carries the sentiment

The language of the words that express the feeling (`ganda`, `nice`, `sira`, `disappointed`):

| Value | Use when |
|---|---|
| `FIL` | the evaluative words are Tagalog/Filipino |
| `ENG` | the evaluative words are English |
| `BOTH` | both languages contribute evaluative words |
| `NONE` | there are no evaluative words (usually score 3) |

"Thank you" and "salamat" alone count as evaluative only when nothing else is.

### `mixed`: opposing sentiments in one sentence

`1` if the sentence contains both a positive and a negative evaluation (even about different things),
otherwise `0`. The score is then the **overall** sentiment: which side the writer lands on.

## Decision rules

* **Delivery complaint, product praise:** `mixed = 1`; score the overall feeling. "Late pero
  maganda" usually lands positive (4).
* **Sarcasm:** label the **intended** sentiment ("Ang galing, sira agad" → 1 or 2) and write
  "sarcasm" in `notes`.
* **Neutral facts** (arrival, size, "ordered 2 pcs") → 3, `carrier = NONE`.
* **Thanks only** ("Salamat po seller") → 4, carrier from the thanks word.
* **Not a review** (promotions, addresses) → 3, `NONE`, note it.

## Worked examples

| # | Sentence | Score | Carrier | Mixed | Why |
|---|---|---|---|---|---|
| 1 | Sobrang ganda ng mga shoes nila. | 5 | FIL | 0 | Intensified praise (`sobrang ganda`). |
| 2 | Highly recommended ang shop na to! | 5 | ENG | 0 | `Highly recommended` + `!`. |
| 3 | Nice quality and true to size po. | 4 | ENG | 0 | Plain praise in English. |
| 4 | Magaan yung shoes kaya gustong-gusto ng baby ko. | 4 | FIL | 0 | Satisfied; `gustong-gusto` is about the child's liking, not intensified praise of the item. |
| 5 | Good buy to Thank you seller sa fast shipping at nice product . | 4 | ENG | 0 | Several plain positives. |
| 6 | I received the item in good condition.thanks din kay kuya rider. | 4 | ENG | 0 | The evaluative words (`good condition`, `thanks`) are English; `din`, `kay kuya` add no evaluation. |
| 7 | I already received the item and its all complete. | 3 | NONE | 0 | A report of arrival and completeness. |
| 8 | Medyo malaki lang sa kanya pero keri pa rin , | 3 | FIL | 1 | A small problem balanced by acceptance. |
| 9 | Kahit super duper late delivery na, maayos naman nakarating no damage Maganda yung shoes. | 4 | BOTH | 1 | Late delivery, but lands positive. |
| 10 | disappointed lng kasi sobrang tagal na shipped pero overall ok | 3 | ENG | 1 | Disappointment and "overall ok" cancel out. |
| 11 | Meju may sira sa lace. | 2 | FIL | 0 | A clear but mild defect. |
| 12 | Mali size, sira items hussle na magreturn. | 1 | BOTH | 0 | Several problems plus frustration. |
