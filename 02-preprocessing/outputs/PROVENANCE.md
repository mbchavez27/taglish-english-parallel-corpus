# Provenance: excluded-sentences.csv

Frozen 2026-09-04 (Asia/Manila).

## Claim

`excluded-sentences.csv` (13,227 rows) is the exact complement of the committed
`taglish-sentences.csv` (49,139 rows): same pipeline run, same code, same input.
`excluded + kept = 62,366` total sentences. Verified by locked reproduction gate (PASS).

## Reproduction gate (PASS)

- Re-ran `clean_text -> sent_tokenize -> token_level_split` verbatim from
  `02-preprocessing/notebooks/preprocessing_pipeline.ipynb`
  (commit 093f1fe == HEAD for these paths; `git diff` empty).
- Input path re-pointed from stale `../../data/shopee_reviews.xlsx` to
  `01-data/shopee_reviews.xlsx` (reorg commit f35a8cf moved the file; no `data/` dir exists).
- Intermediate counts reproduced exactly: 71,978 raw -> 56,027 clean -> 62,366 sentences.
- Kept-set comparison (sentence, tl_ratio, en_ratio): 0 rows only-in-repro,
  0 rows only-in-committed. Row-identical.

## Hashes

- Input `01-data/shopee_reviews.xlsx`: md5 4ed8cffa7b229f96ee1566d0e2dc06f4
- Kept `02-preprocessing/outputs/taglish-sentences.csv`: md5 7e8ac345cc04e720fd1b4ef1cd8f0b53
- Excluded `02-preprocessing/outputs/excluded-sentences.csv`: md5 4e168c73d1dc9763b9191d62a2923454

## Environment

- Python 3.11, `DetectorFactory.seed = 42`, `langid` constrained to ["tl", "en"]
- Reproduction script: /tmp/repro/reproduce_pipeline.py (verbatim notebook logic, not committed)

## Stratum sizes (predicted_label)

- pure_en: 11,106 | pure_tl: 2,102 | undetermined (0,0): 19

## Sampling note

`undetermined` has only 19 rows, so equal 150/stratum allocation is impossible.
Sample is a census of all 19 undetermined + 216 pure_en + 215 pure_tl = 450.
See `04-validation/outputs/sample_key_450.csv` (seed 42).
