# Datasheet: TagEnPC

The structure follows *Datasheets for Datasets* (Gebru et al., 2021). Items marked **TODO(authors)**
need information that is not in the repository.

## Motivation

**Purpose.** A sentence-aligned parallel corpus of naturally occurring Taglish (Tagalog–English
code-switched) text and English, for evaluating Taglish→English MT and studying how meaning and
sentiment carry across the language boundary. Existing Taglish resources such as TweetTaglish
(Herrera, Aich & Parde, 2022) are monolingual. Code-mixed parallel corpora exist for other language
pairs, such as Hinglish in PHINC (Srivastava & Singh, 2020).

**Creators / funding.** TODO(authors).

## Composition

| | |
|---|---|
| Instances | 2,184 sentence pairs (`corpus/tagenpc.csv`) |
| Source side | Taglish sentences from Shopee product reviews, 5–25 words |
| Target side | English: Gemma 4 31B proposal, validated by 3 annotators (2,176 accepted, 8 corrected) |
| Tokens | 26,175 Taglish / 29,720 English (whitespace) |
| Mean length | 11.98 Taglish / 13.61 English words |
| Code-switching | mean 60.5% Tagalog / 39.5% English tokens (detector ratios) |

The numbers are generated in `outputs/results/corpus_statistics.csv`.

**Columns.** `id`, `taglish`, `english`, `mt_proposal`, `validation` (`accepted`/`corrected`/`tied`),
`accept_votes` (0–3), `tl_ratio`, `en_ratio`.

**Is it a sample?** Yes, a non-random one. Of the 49,139 sentences the detector flagged as Taglish, the
first 2,500 in file order with a usable Gemma translation went to annotation (`docs/PROVENANCE.md`).
The raw file is grouped by product listing (44 listings), so the corpus is skewed toward the earliest
listings and their product categories. TODO(authors): list the product categories.

**Sentiment balance.** The source reviews are mostly positive. See the source-sentiment distribution
in `04-evaluation/03-benchmark`.

**Personal information.** Usernames, dates and ratings in the raw file are never carried into derived
files. Review text may still contain names or order details. TODO(authors): run a PII scan before
public release.

## Collection

**How was the data collected?** The authors did not collect the reviews. The raw file
(`data/raw/shopee_reviews.xlsx`: 71,978 reviews from 44 product listings, `index_number` D101–D144)
was provided to us as an existing dataset, so this repository has no collection stage and the
pipeline starts at preprocessing. TODO(authors): name who provided the dataset, cite it if it has a
citation, and record what is known about how they collected it (tool, date range, how the 44
listings were chosen, any inclusion criteria).

**Permission.** TODO(authors): the terms under which the dataset was provided to us, Shopee's terms
of service, and the legal basis for redistributing review text.

**Raw data distribution.** `data/raw/shopee_reviews.xlsx` contains usernames. The repository is
private. Before it is made public, decide whether to release the raw file at all, or a version with
`username` removed.

## Preprocessing and labelling

See `notebooks/01-preprocessing/01-preprocessing.ipynb`: cleaning, sentence splitting and the three-tier
token-level detector (lexicon → Tagalog morphology → `langid`).

**Lexicons.** The Tagalog (≈150 entries) and English (≈75 entries) lexicons were hand-curated from
tokens that `langid` mislabelled in this data. TODO(authors): confirm their origin and state it in the
paper. Words missing from the lexicons are **not removed**. They fall through to the morphology and `langid` tiers, or are skipped when they have 2–3
characters.

**Detector reliability.** Precision 0.874, recall 0.971, F1 0.920 for the `taglish` class (stratum-weighted
population estimates with 95% bootstrap intervals in `outputs/results/detection_reliability_summary.csv`).

**Detector v2 and ablation.** v1 listed five English e-commerce loanwords (`seller`, `order`, `baby`,
`rider`, `shopee`) as Tagalog, which made sentences such as "Thank you seller" look like Taglish. v2
moves them to the English lexicon. Measured on the same gold, v2 has precision 0.920 (vs 0.874) and
F1 0.947 (vs 0.920), with no loss in recall (`notebooks/04-evaluation/04-detector-ablation.ipynb`). The
fix was found by inspecting v1's errors, so batch 2, a random sample of v2's output, is its
independent test. The released corpus was selected by v1. In every batch, human `not_taglish`
judgements decide membership.

**Translation validation.** 3 annotators. Guidelines: `docs/annotation/translation_validation_guidelines.md`.

## Uses

* Test set for Taglish→English MT (`04-evaluation/03-benchmark`).
* Cross-lingual semantic and sentiment alignment analysis.

**Do not use** the corpus to judge whether Gemma beats other systems on reference-based metrics: the
references are validated Gemma outputs.

## Distribution and maintenance

**Will the corpus be public?** TODO(authors): decide where (GitHub release, Hugging Face, Zenodo DOI)
and under which data licence. The MIT licence in `LICENSE` covers the code only.
