# Codebook: Excluded-Sentences False-Negative Audit

Sheet: `04-validation/materials/annotation_sample_450_blank.csv` (450 rows, blinded; strata hidden).
Annotators: 3, independent, no discussion until adjudication.
Final label per row = majority vote (2/3). Full 3-way splits go to adjudication meeting.

## 1. Task

Decide whether each sentence is actually **Taglish** (code-switched Tagalog–English)
that the detection framework wrongly excluded, or truly monolingual / unusable.

## 2. Labels (write exactly one per row, in ann1/ann2/ann3)

| Label | Meaning |
|---|---|
| `taglish` | Contains at least one Tagalog token AND at least one English token. A single switched word counts. |
| `pure_en` | All content words English. |
| `pure_tl` | All content words Tagalog/Filipino. |
| `unclear` | Not a well-formed sentence in either language (gibberish, keyboard smash, spaced-out emphasis like `S U L I T`, pure interjections like `Ok ok ok ok`), or obfuscated beyond reliable judgment. |

Rules:

- **Single-word switch counts.** `Ang ganda nito good` → `taglish`. `This product is really maganda` → `taglish`.
- **Proper nouns don't count.** Brand/courier names (`Shopee`, `J&T`) and `@mentions` are ignored when judging.
- **Abbreviations count if recognizable.** `pls` (= please), `ty` (= thank you) count as English.
- **If `taglish`, copy the switched span** into `switched_span` (the minority-language word or phrase).
- **Loanword-edge flag (important).** The framework treats `seller, shopee, baby, order, rider`
  as Filipino loanwords (NOT English). If the ONLY English candidate in the sentence is one of
  these five, label according to YOUR judgment and write `loanword-edge` in `notes`.
  Example: `Mabait din po ung seller.` — if you judge `seller` as an English switch, label
  `taglish` + `notes=loanword-edge`. Do not force yourself to match the framework; the
  disagreement IS the finding.
- **Stylized/obfuscated text.** Sentences in decorative unicode
  (e.g. `Tʜᴀɴᴋ ᴜ ᴘᴏ ᴍᴀɢᴀɴᴅᴀ…`) that you can read as Taglish: label `taglish` +
  `notes=stylized-unicode`. Pure gibberish/keyboard smash → `unclear`.

## 3. Gold examples (calibrate on these 10 first; discuss any disagreement before full labeling)

| # | Sentence | Gold label | Why |
|---|---|---|---|
| 1 | `Ang ganda nito good` | `taglish` | Single English word in Tagalog sentence counts. |
| 2 | `This product is really maganda` | `taglish` | Single Tagalog word in English sentence counts. |
| 3 | `I am really happy with this product.` | `pure_en` | Fully English, no Tagalog token. |
| 4 | `What you see is what you get.` | `pure_en` | Fully English fixed expression. |
| 5 | `sobrang natuwa at nagustuhan ng anak ko.` | `pure_tl` | Fully Tagalog, no English content word. |
| 6 | `Mabait din po ung seller.` | `taglish` + `loanword-edge` | Only switch candidate is `seller`; framework calls it a loanword — flag it. |
| 7 | `Grabe gustong gusto sya ng baby ko.` | `taglish` + `loanword-edge` | Same: only candidate is `baby`. |
| 8 | `Ang bait din ni seller.` | `taglish` + `loanword-edge` | Same pattern, minimal sentence. |
| 9 | `S U L I T` | `unclear` | Spaced-out emphasis; no classifiable switch. |
| 10 | `I super duper love it.` | `pure_en` | All tokens English despite expressive repetition. |

## 4. Procedure

1. Label the 10 gold rows (provided separately) first; join the calibration call if any disagree.
2. Label all 450 rows independently. ~30–60 s per row.
3. Leave `final` empty — it is computed by majority vote after collection.
4. Reliability target: Fleiss' κ ≥ 0.6 overall; κ is also computed per (hidden) stratum.
