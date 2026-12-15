# Translation checklist

**Used in:** the parallel set (Phase 3). Piloted on the first 50 Qwen drafts of Phase 3, not in the
Phase 1 practice round (no drafts exist before Phase 3). **Version:** 1.0 (draft, 2026-12-16).
Changes are logged in [`CHANGELOG.md`](CHANGELOG.md).

## The task

Each item shows a Taglish sentence and a machine-drafted English translation. Decide whether the
draft is a correct, natural English rendering of **the whole sentence**, and fix it if not. The
result becomes the gold reference, so a draft is accepted only if you would publish it unchanged.

| Field | Values |
|---|---|
| `accept` | `1` the draft is correct and natural · `0` it needs any change |
| `reason` (if `0`) | one of: `meaning error`, `omission`, `addition`, `sentiment change`, `untranslated Taglish`, `fluency`, `other` |
| `severity` (if `0`) | `minor` meaning intact, phrasing off · `major` part of the meaning lost or changed · `critical` the meaning or the sentiment is wrong |
| `corrected` (if `0`) | your full corrected English translation |

If several problems apply, give the most severe one as `reason` and fix all of them.

## What a good translation does

* **Translates everything.** No Tagalog left over (except names), and nothing dropped: particles
  like `po` become politeness ("please", "thank you", or a softer tone) where English needs it, and
  may be left unexpressed otherwise.
* **Keeps the sentiment and its strength.** `sobrang ganda` is "really beautiful", not "nice";
  `medyo` is "a bit", not "very".
* **Keeps the English parts as written**, fixing only spelling or grammar that a fluent writer would
  fix ("its all complete" → "it's all complete").
* **Reads like natural English review text**, not word-for-word.
* **Keeps names, sizes, numbers and emoji** as they are.

## Worked examples

(Drafts below are illustrative of typical machine errors.)

| # | Source | Draft | accept | reason / severity | Corrected |
|---|---|---|---|---|---|
| 1 | Nice quality and true to size po. | Nice quality and true to size. | 1 | | |
| 2 | Mabait din po ung seller. | The seller is also kind. | 1 | | |
| 3 | Sobrang ganda ng mga shoes nila. | Their shoes are nice. | 0 | sentiment change / major | Their shoes are really beautiful. |
| 4 | Medyo malaki lang sa kanya pero keri pa rin | It's big on him but okay. | 0 | meaning error / minor | It's just a bit big on him, but it's still fine. |
| 5 | Salamat seller at sa nagdeliver po. | Thank you seller. | 0 | omission / major | Thank you, seller, and to the one who delivered it. |
| 6 | Meju may sira sa lace. | The lace is a bit damaged. | 1 | | |
| 7 | Natuwa ako sa order ko. | I am happy with my order, highly recommended! | 0 | addition / major | I'm happy with my order. |
| 8 | Gandaaaaa Nadelay ng dating pero apaka ganda . | Beautiful. It was delayed but very nice. | 0 | sentiment change / minor | So beautiful! It arrived late, but it's really beautiful. |
| 9 | Ayaw na nyang ipahubad pagkasukat ng sapatos | He doesn't want to ipahubad the shoes. | 0 | untranslated Taglish / major | Once he tried the shoes on, he didn't want to take them off. |
| 10 | Mali size, sira items hussle na magreturn. | Wrong size, broken items, it's a hassle to return. | 1 | | |
| 11 | ang ganda panget lng ung shoe box pero ang perfect ng shoes | The shoe box is ugly and the shoes are not perfect. | 0 | sentiment change / critical | So pretty. Only the shoe box is ugly, but the shoes are perfect. |
| 12 | I received the item in good condition.thanks din kay kuya rider. | I received the item in good condition. Thanks also to the rider. | 1 | | |
