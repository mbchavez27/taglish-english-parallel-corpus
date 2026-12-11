# PinoyBot word-level language labels

`final_annotations.csv` is copied unchanged from PinoyBot, a word-level Filipino–English language
identifier: <https://github.com/mbchavez27/pinoybot>, commit `5789725e4cf64dca797a1028235ab503dfa206ec`,
file `data/final_annotations.csv`. Licence: MIT (Copyright (c) 2025 Max Chavez).

* 23,150 tokens from 1,310 sentences of Filipino–English text (CoHFiE corpus).
* Columns: `word_id`, `sentence_id`, `word`, `label` (FIL / ENG / OTH), `is_ne`, `is_spelling_correct`.
* Labels were proposed by an LLM and then validated by hand by student annotators.

It is used as training data for the v2 word-level detector
(`notebooks/02-language-identification/02-word-lid-training.ipynb`). The domain is formal and
historical text, not product reviews. The Shopee token gold (`data/raw/annotations/token_lid.csv`)
closes that gap.

TODO(authors): add the PinoyBot citation (authors, venue/course, year) and confirm the
annotation procedure above.
