# Sentiment guidelines

**Used in:** the practice round (Phase 1), the parallel set (Phase 3) and the sentiment check of
translations (Phase 4). **Version:** 2.0 (2026-12-16). Changes are logged in
[`CHANGELOG.md`](CHANGELOG.md).

## The task

Give each sentence **one label**. Judge **the sentence alone**, not the whole review you imagine it
came from, and judge the **writer's** feeling about the purchase (product, seller, delivery).

| Label | Use it when | Example |
|---|---|---|
| `positive` | the writer is satisfied, praises, thanks or recommends | Nice quality and true to size po. |
| `negative` | the writer complains, is disappointed, or reports a defect or problem | Mali size, sira items hussle na magreturn. |
| `neutral` | there is no evaluation, only a fact | I already received the item and its all complete. |
| `mixed` | the sentence has **both** a positive and a negative evaluation, even if one is stronger | disappointed lng kasi sobrang tagal na shipped pero overall ok |

## Rules

* **Both sides present → `mixed`**, whichever side is stronger. Don't weigh them.
* **Sarcasm:** label the intended meaning ("Ang galing, sira agad" → `negative`) and write
  "sarcasm" in `notes`.
* **Thanks only** ("Salamat po seller") → `positive`.
* **A fact with no feeling** (arrival, size, quantity) → `neutral`.
* **Not a review** (promotions, verses, addresses) → `neutral`, and write "not a review" in `notes`.
* **Unsure?** Pick the label your first reading gives and explain in `notes`.

## Worked examples

| # | Sentence | Label | Why |
|---|---|---|---|
| 1 | Sobrang ganda ng mga shoes nila. | `positive` | Praise. |
| 2 | Highly recommended ang shop na to! | `positive` | Recommends. |
| 3 | Salamat seller at sa nagdeliver po. | `positive` | Thanks only. |
| 4 | Good buy to Thank you seller sa fast shipping at nice product . | `positive` | Several positives, no negative. |
| 5 | I already received the item and its all complete. | `neutral` | A report of arrival. |
| 6 | natanggap ko na po yung order ko. | `neutral` | A fact, no evaluation. |
| 7 | Meju may sira sa lace. | `negative` | A defect. |
| 8 | Mali size, sira items hussle na magreturn. | `negative` | Several problems. |
| 9 | Kahit super duper late delivery na, maayos naman nakarating no damage Maganda yung shoes. | `mixed` | Late delivery (negative) and good shoes (positive). |
| 10 | disappointed lng kasi sobrang tagal na shipped pero overall ok | `mixed` | Disappointment and "overall ok". |
| 11 | Medyo malaki lang sa kanya pero keri pa rin , | `mixed` | A problem (too big) and acceptance. |
| 12 | Dumating Saakin Pang Babae Sayang Bayad Ko | `negative` | Wrong item received; "sayang bayad" (wasted money). |
