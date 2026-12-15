# Taglish definition

**Used in:** the practice round (Phase 1), detector validation (Phase 2) and the parallel set
(Phase 3). **Version:** 1.0 (draft, 2026-12-16). Changes are logged in [`CHANGELOG.md`](CHANGELOG.md).

## The task

Read one sentence from a Shopee product review and give it **one label**. Work alone, and go with
your first natural reading. Don't look words up and don't discuss items until adjudication.

| Label | Use it when | Kept in the corpus? |
|---|---|---|
| `taglish` | the sentence has **at least one Tagalog/Filipino word and at least one English word** | yes |
| `pure_en` | every word that counts is English | no |
| `pure_tl` | every word that counts is Tagalog/Filipino | no |
| `other_lang` | the sentence has **any Cebuano (Bisaya) or other non-Tagalog Philippine-language word**, e.g. `kaayo`, `nindot`, `gyud`, `ug`, `pud`, `diri` | no (removed) |
| `unclear` | not a readable sentence: spaced-out letters (`S U L I T`), keyboard mash, only symbols or emoji, or you cannot tell what language it is | no |

A single switched word is enough: `taglish` does not need a balance between the languages.

## Decide in this order

1. Is it unreadable? → `unclear`.
2. Is there any Cebuano or other non-Tagalog Philippine-language word? → `other_lang`.
3. Otherwise, count the words below and pick `taglish`, `pure_en` or `pure_tl`.

## Which words count, and as what

* **English loanwords count as English**, even inside a Tagalog sentence: `seller`, `order`,
  `rider`, `size`, `item`, `parcel`, `quality`, `baby`, `shoes`, `design`.
* **Words fully absorbed into Filipino count as Tagalog**, even if they came from Spanish or
  English: `presyo`, `sapatos`, `pera`, `kuya`, `ate`, `sulit`, `libre`.
* **A Tagalog affix on an English word counts as both** (so the sentence is `taglish`):
  `nag-order`, `nagdeliver`, `i-ship`, `na-receive`, `magreturn`.
* **Names and brands count as neither**: `Shopee`, `J&T`, `GCash`, `Lazada`, `Nike`, people's names.
* **Short forms count if you recognize them**: `ty`, `pls`, `ok`, `thx` are English; `nmn`, `lng`,
  `kc`, `sna` are Tagalog. Misspellings count as the word they spell (`slamat` = Tagalog).
* **Particles count as Tagalog**: `po`, `na`, `pa`, `lang`, `naman`, `din`. So English + `po` is
  `taglish`.
* **Numbers, prices, sizes and emoji count as neither.**

## Worked examples

| # | Sentence | Label | Why |
|---|---|---|---|
| 1 | Ang ganda nito good | `taglish` | One English word in a Tagalog sentence is enough. |
| 2 | Nice quality and true to size po. | `taglish` | `po` is Tagalog. |
| 3 | Mabait din po ung seller. | `taglish` | `seller` is an English loanword. |
| 4 | Natuwa ako sa order ko. | `taglish` | `order` is an English loanword. |
| 5 | Salamat seller at sa nagdeliver po. | `taglish` | `nagdeliver` counts as both; `seller` is English anyway. |
| 6 | Sulit na sulit sa presyo.. | `pure_tl` | `presyo` and `sulit` are absorbed into Filipino. |
| 7 | Gustong-gusto talaga ng anak q yung sapatos at sinuot niya to agad. | `pure_tl` | `sapatos` is Filipino; `q` is a short form of `ko`. |
| 8 | I already received the item and its all complete. | `pure_en` | Every word is English. |
| 9 | Super fast delivery thanks to J&T courrier. | `pure_en` | `J&T` counts as neither; the rest is English (`courrier` is a misspelling). |
| 10 | Thankyou po kay seller at kay J&T rider | `taglish` | `po`, `kay`, `at` are Tagalog; `seller`, `rider` English; `J&T` neither. |
| 11 | Nindot cya ug sakto ra kaayu sa akong anak | `other_lang` | Cebuano (`nindot`, `ug`, `ra`, `kaayu`). |
| 12 | Nasira lang yung box … pero sa item ok kaayo. | `other_lang` | One Cebuano word (`kaayo`) is enough to remove it. |
| 13 | S U L I T | `unclear` | Spaced-out letters, not a readable sentence. |
| 14 | D i s a p p o i n't e d | `unclear` | Same. |

## Edge cases

* **Two languages only through names** ("Thank you Shopee"): names don't count → `pure_en`.
* **Same word, either language** (`sale`, `bag`, `size` are also used in Tagalog): count it as
  English if it reads as English to you, as above.
* **English sentence quoted inside a Tagalog review**: still one sentence; count every word.
* **A pasted text that is not a review** (promotions, verses, addresses): label the language as
  written. Note "not a review" in `notes`.
* **Unsure between `taglish` and `pure_*`**: pick the one your first reading gives, and explain in
  `notes`. Adjudication uses the notes.
