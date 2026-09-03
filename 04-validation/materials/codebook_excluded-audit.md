# Codebook: Excluded-Sentences False-Negative Audit

Sheet: `04-validation/materials/annotation_sample_450_blank.csv` (450 rows, blinded).
Annotators: 3, independent, no discussion until adjudication.
Final label per row = majority vote (2/3). Full 3-way splits go to adjudication meeting.

## 1. Task

Decide whether each sentence is actually **Taglish** that the detection framework
wrongly excluded, or truly monolingual / unusable. One label per row, nothing else.

## 2. Labels (write exactly one of these in your ann_ column)

| Label | Meaning |
|---|---|
| `taglish` | Contains at least one Tagalog token AND at least one English token. A single switched word counts. |
| `pure_en` | All content words English. |
| `pure_tl` | All content words Tagalog/Filipino. |
| `unclear` | Not a well-formed sentence in either language (gibberish, keyboard smash, spaced-out emphasis like `S U L I T`, pure interjections like `Ok ok ok ok`). |

Rules:

- **Single-word switch counts.** `Ang ganda nito good` → `taglish`. `This product is really maganda` → `taglish`.
- **Judge naturally.** Words like `seller`, `shopee`, `baby`, `order`, `rider` count as English
  if they read as English to you. Do not overthink loanword status — your first natural reading is the label.
- **Proper nouns don't count.** Brand/courier names (`Shopee`, `J&T`) are ignored when judging.
- **Abbreviations count if recognizable.** `pls` (= please), `ty` (= thank you) count as English.

## 3. Gold examples (label these 10 first; discuss any disagreement before the full 450)

| # | Sentence | Gold label | Why |
|---|---|---|---|
| 1 | `Ang ganda nito good` | `taglish` | Single English word in a Tagalog sentence counts. |
| 2 | `This product is really maganda` | `taglish` | Single Tagalog word in an English sentence counts. |
| 3 | `I am really happy with this product.` | `pure_en` | Fully English, no Tagalog token. |
| 4 | `What you see is what you get.` | `pure_en` | Fully English fixed expression. |
| 5 | `sobrang natuwa at nagustuhan ng anak ko.` | `pure_tl` | Fully Tagalog, no English content word. |
| 6 | `Mabait din po ung seller.` | `taglish` | `seller` reads as English here. |
| 7 | `Grabe gustong gusto sya ng baby ko.` | `taglish` | `baby` reads as English here. |
| 8 | `I super duper love it.` | `pure_en` | All tokens English despite expressive repetition. |
| 9 | `S U L I T` | `unclear` | Spaced-out emphasis; no classifiable switch. |
| 10 | `Ok ok ok ok ok ok` | `unclear` | Pure interjection, no sentence content. |

## 4. Procedure

1. Label the 10 gold rows first; join the calibration call if any disagree.
2. Label all 450 rows independently. ~30–60 s per row.
3. Leave `final` computation to the lead — majority vote after collection.
4. Reliability target: Fleiss' κ ≥ 0.6 overall.
