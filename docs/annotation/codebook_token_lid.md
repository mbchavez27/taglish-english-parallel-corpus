# Codebook: Word-Level Language Labels (Shopee tokens)

Sheet: `docs/annotation/token_lid_blank.csv`. It has 1,988 tokens from 200 randomly sampled review
sentences, made by `notebooks/02-language-identification/01-token-annotation-sample.ipynb`. Save the
filled sheet as `data/raw/annotations/token_lid.csv`, with the same columns and `label` filled in.

The labels match PinoyBot's (`data/external/pinoybot/`), so both sources can train one model.

## 1. Task

Give every token one label. The full sentence appears in the `sentence` column on its first token's
row. Read it before labelling that sentence's tokens. Do not change `token`, `sent_index`, `split`
or `token_index`.

## 2. Labels

| Label | Meaning | Examples |
|---|---|---|
| `FIL` | Filipino/Tagalog word, including Spanish-origin words fully absorbed into Filipino, and informal spellings | `ganda`, `sobrang`, `namn`, `sktobs`, `presyo`, `medyo`, `sakto` |
| `ENG` | English word, **including e-commerce loanwords** used in Filipino sentences, and English abbreviations | `seller`, `order`, `baby`, `rider`, `quality`, `pls`, `ty` |
| `OTH` | Not a word of either language: names, brands, couriers, places, interjections, laughter, keyboard noise | `Shopee`, `J&T`, `Lazada`, `Nike`, `hahaha`, `huhu`, `eh`, `ay` |
| `CS` | One token mixing both languages | `naglunch`, `pina-explain`, `nag-order`, `i-check` |

## 3. Rules

* **Loanwords are English.** This follows the detection-audit codebook. If an English word reads
  as English to you (`seller`, `order`, `rider`, `item`, `size`), label it `ENG`, even inside a fully
  Filipino sentence.
* **Absorbed words are Filipino.** Words that are spelled the Filipino way and no longer read as
  borrowings (`presyo`, `sapatos`, `kwarto`, `syempre`) are `FIL`.
* **Shopee as a brand is `OTH`.** It is a name, not a language signal. The same goes for any brand
  or shop name.
* **Use the sentence to decide ambiguous spellings.** `may` is `FIL` in "may sira" and `ENG` in
  "may arrive late". `at` is `FIL` in "maganda at matibay" and `ENG` in "at the store".
* **Misspellings keep their language.** `recieved` → `ENG`, `mgnda` → `FIL`.
* **Unsure?** Pick your best guess and write `?` in a `notes` column if you add one. Don't leave
  `label` blank.

## 4. Split

`split` = `train` (120 sentences) or `test` (80 sentences) was assigned at random (seed 42). Label
both the same way. The test tokens are held out to measure the final model.
