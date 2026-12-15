---
jupyter:
  jupytext:
    text_representation:
      extension: .md
      format_name: markdown
      format_version: '1.3'
      jupytext_version: 1.19.6
  kernelspec:
    display_name: Python 3
    language: python
    name: python3
---

# 01-preprocessing / 01-candidate-pool · Phase 0

**Stage:** `01-preprocessing`, the first stage of the pipeline. There is no collection stage: the
Shopee reviews were a provided dataset. **Spec:** [`SPEC.md`](SPEC.md). **Plan:** [`PLAN.md`](../../PLAN.md).

**Purpose.** Turn the raw reviews into the **candidate pool**: every sentence that could enter the
corpus, labelled by language token by token, with the sentences that count as Taglish marked and
their code-mixing described. Later stages sample from this pool (detector validation, the
parallel set), so every removal is logged and every number below is reproducible.

| | Path |
|---|---|
| Input | `data/raw/shopee_reviews.xlsx` (the provided reviews) |
| Input | `data/raw/annotations/v1/`, `data/external/v1-reference/stratum_sizes.csv` (AILRIC 2026 gold, for an indicative precision) |
| Output | `data/processed/candidate-pool.csv` (one row per sentence) |
| Output | `results/pipeline_flow.csv` (the paper's flow table) |
| Output | `results/inclusion_sensitivity.csv`, `results/mix_distribution.csv` |
| Output | `figures/cmi_distribution.png` |

The notebook follows steps 1–4 of the corpus construction pipeline in `PLAN.md`:

1. **Cleaning:** clean reviews → split into sentences → keep 5–25 words → drop exact and near-duplicates.
2. **Token-level language ID:** detector v3 labels every token `TL`, `EN`, `MIX`, `NE`, `UNIV` or `UNK`.
3. **Inclusion:** a sentence is Taglish with at least one Tagalog and one English token (k = 1).
4. **Describing the mixing:** CMI, switch points, `mix_bin` and `dominant_lang`.

**Reproducibility.** Every step is deterministic (`langid` is restricted to Tagalog and English and
does not sample; the bootstrap uses `SEED = 42`). `make verify` checks the pool and the result
tables against `checksums.sha256`.


## Setup

Imports, paths and the run's constants. Paths come from `tagenpc.paths`, so the notebook runs from
any working directory; its own tables and figures go next to it in `results/` and `figures/`.

```python
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tagenpc import cmi as mixing
from tagenpc.detector import label_counts, label_from_counts, tag_tokens_v3
from tagenpc.evaluation import stratified_prf
from tagenpc.gold import load_detection_gold
from tagenpc.paths import EXTERNAL, PROCESSED, RAW, ROOT
from tagenpc.preprocessing import (
    MAX_WORDS, MIN_WORDS, clean_reviews_v3, drop_exact_duplicates, filter_length, lid_text,
    near_duplicate_key, split_sentences,
)

STAGE = ROOT / "01-preprocessing" / "01-candidate-pool"
RESULTS, FIGURES = STAGE / "results", STAGE / "figures"
for d in (RESULTS, FIGURES, PROCESSED):
    d.mkdir(parents=True, exist_ok=True)

SEED = 42
K = 1                      # inclusion threshold: at least K Tagalog and K English tokens
RATIO_MIN = 0.20           # the stricter "each language ≥ 20%" rule, reported for sensitivity only
pd.set_option("display.max_colwidth", 120)

flow = []                  # one row per step: the paper's flow table


def log_step(step, unit, items_in, items_out, reason):
    """Record one pipeline step; items_removed is derived, so in − removed = out always holds."""
    flow.append({"step": step, "unit": unit, "items_in": items_in,
                 "items_removed": items_in - items_out, "items_out": items_out, "reason": reason})
```

## Step 1 · Cleaning

### 1a. Load the raw reviews

Only the free-text `comment` column is used. Usernames, dates and ratings are dropped here and
never reach a derived file (the `rating` column is empty anyway).

```python
raw = pd.read_excel(RAW / "shopee_reviews.xlsx")["comment"]
print(f"Raw reviews: {len(raw):,}")
```

**Read-out:** _to be filled after the first run (raw)._


### 1b. Clean the review text

`clean_reviews_v3` is v1's cleaning (encoding repair, NFKC, HTML entities, Shopee template fields,
URLs, emails, @mentions, emoji, emoticons, control characters, whitespace), plus the two template
labels v1 misses, `Design:` and `Pack:`. Those are removed only at the start of a line, where
Shopee puts them, so "…mamili ng design:/" inside a sentence is left alone. Reviews of ≤ 2 or
≥ 1,000 characters and exact duplicate reviews are then dropped.

```python
reviews = clean_reviews_v3(raw)
log_step("clean reviews", "reviews", len(raw), len(reviews),
         "empty after cleaning (≤ 2 chars), over-long (≥ 1,000 chars) or exact duplicate review")
print(f"Clean reviews: {len(reviews):,} (removed {len(raw) - len(reviews):,})")
```

**Read-out:** _to be filled after the first run (clean)._


### 1c. Split reviews into sentences

NLTK's punkt tokenizer splits each review; empty pieces are dropped. `source_review_id` links each
sentence to its cleaned review. The unit changes here from reviews to sentences, so this row of
the flow table has no "removed" count of its own.

```python
sentences = split_sentences(reviews)
flow.append({"step": "split into sentences", "unit": "reviews → sentences", "items_in": len(reviews),
             "items_removed": np.nan, "items_out": len(sentences), "reason": "unit change"})
print(f"Sentences: {len(sentences):,} from {sentences['source_review_id'].nunique():,} reviews")
```

**Read-out:** _to be filled after the first run (split)._


### 1d. Keep sentences of 5–25 words

Shorter pieces are fragments with too little content to judge or translate; longer ones are
run-ons that machine translation handles poorly. Words are whitespace tokens.

```python
n_before = len(sentences)
sentences = filter_length(sentences, MIN_WORDS, MAX_WORDS)
log_step("length filter", "sentences", n_before, len(sentences), f"fewer than {MIN_WORDS} or more than {MAX_WORDS} words")
print(f"{MIN_WORDS}–{MAX_WORDS}-word sentences: {len(sentences):,} (removed {n_before - len(sentences):,})")
```

**Read-out:** _to be filled after the first run (length)._


### 1e. Drop exact duplicate sentences

The same sentence often appears in many reviews ("Thank you seller!"). The first occurrence is
kept. Up to this point the pool is exactly v1's 62,366-sentence pool, apart from the few sentences
affected by the `Design:` / `Pack:` fix.

```python
n_before = len(sentences)
sentences = drop_exact_duplicates(sentences)
log_step("exact duplicates", "sentences", n_before, len(sentences), "identical to an earlier sentence")
print(f"Unique sentences: {len(sentences):,} (removed {n_before - len(sentences):,})")
```

**Read-out:** _to be filled after the first run (exact)._


### 1f. Drop near-duplicate sentences

Sentences that differ only in case, punctuation, digits or emoji ("Ganda!! Salamat po" vs
"ganda salamat po") would otherwise inflate the pool and could leak across the train/test split.
`near_duplicate_key` keeps only lowercase letters and single spaces; the first sentence with each
key is kept. A key comparison is enough here, so MinHash is not needed.

```python
n_before = len(sentences)
sentences["near_key"] = sentences["sentence"].map(near_duplicate_key)
examples = sentences[sentences.duplicated("near_key", keep=False)].sort_values("near_key").head(6)
sentences = sentences.drop_duplicates("near_key").drop(columns="near_key").reset_index(drop=True)
log_step("near-duplicates", "sentences", n_before, len(sentences), "same text once case, punctuation and digits are removed")
print(f"After near-duplicate removal: {len(sentences):,} (removed {n_before - len(sentences):,})")
examples[["sentence"]]
```

**Read-out:** _to be filled after the first run (near)._


### 1g. Assign stable IDs

Every sentence gets `sentence_id = s-00000…` in pool order, and every review that contributes a
sentence gets `review_id = r-00000…` in order of first appearance. Every later file joins on
`sentence_id`; `review_id` keeps sentences from one review in the same split. These are new
numbers, not v1's `sent_index`.

```python
sentences["sentence_id"] = [f"s-{i:05d}" for i in range(len(sentences))]
review_order = {r: j for j, r in enumerate(pd.unique(sentences["source_review_id"]))}
sentences["review_id"] = sentences["source_review_id"].map(lambda r: f"r-{review_order[r]:05d}")
assert sentences["sentence_id"].is_unique
assert sentences.groupby("review_id")["source_review_id"].nunique().eq(1).all()
print(f"{len(sentences):,} sentences from {len(review_order):,} reviews")
```

**Read-out:** _to be filled after the first run (ids)._


## Step 2 · Token-level language ID (detector v3)

Language ID runs on a **LID copy** of each sentence: lowercased, with URLs, prices (`₱199`) and
numbers with units (`3pcs`, `10:30`) replaced by the mask token `<m>`. The original sentence is
kept for translation.

Detector v3 (`tagenpc/detector.py::tag_tokens_v3`) gives every token exactly one label, applying
the rules earliest first:

| Label | Rule |
|---|---|
| `UNIV` | a mask or a number |
| `NE` | a brand, courier or e-wallet on the reviewed brand list (`BRANDS`) |
| `MIX` | a Tagalog affix on an English root (`nag-order`, `nagdeliver`, `i-ship`, `nag-oorder`) |
| `TL` / `EN` | the v2 tiers: lexicon → Tagalog affixes → `langid` (tokens of 4+ letters) |
| `UNK` | any token no rule labelled |

E-commerce loanwords (`seller`, `order`, `shopee`, `item`, `sale`, …) count as English, as in v2.
Single letters are skipped, as in v1.

**`UNK`.** Most unlabelled tokens are short Tagalog or English words (`to`, `in`, `di`, `nag`) that
the tiers skip because `langid` cannot judge 2–3-letter strings: it returns the same score for all
of them. `UNK`, `NE` and `UNIV` count toward neither language.

**No other-language label.** The corpus is Tagalog–English only, and the detector knows only those
two languages. Other Philippine languages (e.g. Cebuano) are not detected: their words get `TL`,
`EN` or `UNK` like any other token, and the human `not_taglish` judgements in Phases 2–3 reject
such sentences.

```python
sentences["lid_text"] = sentences["sentence"].map(lid_text)
tags = [tag_tokens_v3(s) for s in sentences["lid_text"]]
counts = pd.DataFrame([label_counts(t) for t in tags])
counts.columns = [f"n_{c.lower()}" for c in counts.columns]
sentences = pd.concat([sentences, counts], axis=1)

totals = counts.sum().rename("tokens").to_frame()
totals["share"] = (totals["tokens"] / totals["tokens"].sum()).round(4)
totals
```

**Read-out:** _to be filled after the first run (lid)._


A few labelled sentences, as a sanity check of the rules (one per label where possible):

```python
def show(i):
    return " ".join(f"{tok}/{lab}" for tok, lab in tags[i])

for lab in ["n_mix", "n_ne", "n_univ", "n_unk"]:
    i = int(np.flatnonzero(sentences[lab] > 0)[0])
    print(f"{lab:7} {show(i)}")
```

**Read-out:** _to be filled after the first run (examples)._


## Step 3 · Inclusion

A sentence is **Taglish** when it has at least `K = 1` Tagalog and one English token. `MIX` tokens
count toward both languages; `NE`, `UNIV` and `UNK` count toward neither. Why k = 1 (and not a
ratio threshold) is argued in `PLAN.md`: on the AILRIC 2026 gold, k = 2 removed about three
genuine Taglish sentences for every false positive, and human judgements in Phase 2 remove
false positives anyway.


### 3a. Label every sentence

`v3_label` is one of `taglish`, `pure_tl`, `pure_en` or `undetermined`. Every
sentence stays in the pool with its label: Phase 2 samples the rejected labels too, to measure
recall.

```python
count_cols = {"TL": "n_tl", "EN": "n_en", "MIX": "n_mix", "NE": "n_ne", "UNIV": "n_univ", "UNK": "n_unk"}
row_counts = [{lab: r[col] for lab, col in count_cols.items()} for r in sentences[list(count_cols.values())].to_dict("records")]
sentences["v3_label"] = [label_from_counts(c, k=K) for c in row_counts]

n_pool = len(sentences)
n_taglish = int((sentences["v3_label"] == "taglish").sum())
log_step("not Taglish", "sentences", n_pool, n_taglish, f"fewer than k = {K} Tagalog or English tokens (pure_tl, pure_en, undetermined)")
sentences["v3_label"].value_counts().to_frame("sentences")
```

**Read-out:** _to be filled after the first run (labels)._


### 3b. Inclusion sensitivity

How the number of Taglish sentences depends on the rule: k = 1, 2 and 3, and the stricter ratio
rule (each language at least 20% of its lexical tokens). The **indicative precision and recall**
come from the AILRIC 2026 human gold: 2,950 sentences sampled by the v1 detector's label, weighted
by each stratum's size in the v1 pool. They are indicative because that gold was not a random
sample of this pool; Phase 2 measures v3 on new random gold.

```python
n_tl = sentences["n_tl"] + sentences["n_mix"]
n_en = sentences["n_en"] + sentences["n_mix"]
minority_share = np.minimum(n_tl, n_en) / (n_tl + n_en).replace(0, np.nan)

gold = load_detection_gold(ROOT)
gold_counts = [label_counts(tag_tokens_v3(lid_text(s))) for s in gold["sentence"]]
gold_tl = np.array([c["TL"] + c["MIX"] for c in gold_counts])
gold_en = np.array([c["EN"] + c["MIX"] for c in gold_counts])
sizes = pd.read_csv(EXTERNAL / "v1-reference" / "stratum_sizes.csv").groupby("v1_label")["n"].sum()

rules = {f"k = {k}": (lambda tl, en, k=k: np.minimum(tl, en) >= k) for k in (1, 2, 3)}
rules["each language ≥ 20%"] = lambda tl, en: (np.minimum(tl, en) >= 1) & (np.minimum(tl, en) / np.maximum(tl + en, 1) >= RATIO_MIN)

rows = []
for name, rule in rules.items():
    in_pool = rule(n_tl.to_numpy(), n_en.to_numpy())
    pred = rule(gold_tl, gold_en)
    prf = stratified_prf(pred, gold["gold_taglish"].to_numpy(), gold["v1_label"].to_numpy(), sizes, n_boot=2000, seed=SEED)
    rows.append({"rule": name, "taglish_sentences": int(in_pool.sum()),
                 "precision_v1_gold": round(prf["precision"], 3), "recall_v1_gold": round(prf["recall"], 3),
                 "f1_v1_gold": round(prf["f1"], 3)})
sensitivity = pd.DataFrame(rows)
sensitivity
```

**Read-out:** _to be filled after the first run (sensitivity)._


## Step 4 · Describing the mixing

For every sentence (`tagenpc/cmi.py`):

* **`cmi`**: the code-mixing index of Das & Gambäck (2014), `100 × (1 − max(n_tl, n_en) / (n − u))`,
  where `n − u` counts `TL`, `EN` and `MIX` tokens. 0 is monolingual; 50 is an even split.
* **`switch_points`**: language changes between consecutive Tagalog/English tokens, plus one per `MIX` token.
* **`mix_bin`** (Taglish sentences only): fixed cut points, not pool terciles, so the bins mean the
  same thing in every split and paper. `low` CMI < 20 (one language only inserted), `mid` 20–40
  (one language dominant), `high` ≥ 40 (balanced).
* **`dominant_lang`**: `tl`, `en` or `tie`. With `mix_bin` it gives Tagalog-dominant, balanced
  and English-dominant Taglish.

```python
labels_per_sentence = [[lab for _, lab in t] for t in tags]
sentences["cmi"] = [mixing.cmi(l) for l in labels_per_sentence]
sentences["switch_points"] = [mixing.switch_points(l) for l in labels_per_sentence]
sentences["dominant_lang"] = [mixing.dominant_lang(l) for l in labels_per_sentence]
is_taglish = sentences["v3_label"] == "taglish"
sentences["mix_bin"] = np.where(is_taglish, sentences["cmi"].map(mixing.mix_bin), "")

mix = (sentences[is_taglish].groupby(["mix_bin", "dominant_lang"]).size()
       .unstack(fill_value=0).reindex(["low", "mid", "high"]))
mix["total"] = mix.sum(axis=1)
mix["share"] = (mix["total"] / mix["total"].sum()).round(4)
mix
```

**Read-out:** _to be filled after the first run (mix)._


The CMI distribution of the Taglish sentences, with the two bin cut points:

```python
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.hist(sentences.loc[is_taglish, "cmi"], bins=50, color="#4C72B0")
for cut in mixing.MIX_BIN_CUTS:
    ax.axvline(cut, color="black", linestyle="--", linewidth=1)
ax.set_xlabel("CMI (0 = monolingual, 50 = even split)")
ax.set_ylabel("Taglish sentences")
ax.set_title("Code-mixing index of the candidate pool")
fig.tight_layout()
fig.savefig(FIGURES / "cmi_distribution.png", dpi=150)
print(sentences.loc[is_taglish, ["cmi", "switch_points"]].describe().round(2))
```

**Read-out:** _to be filled after the first run (cmi)._


## Save the outputs

* `data/processed/candidate-pool.csv`: every sentence with its IDs, label, token counts and mixing description.
* `results/pipeline_flow.csv`: every step, with items in, removed and out. The check below confirms in − removed = out wherever the unit does not change.
* `results/inclusion_sensitivity.csv` and `results/mix_distribution.csv`.

All are written as UTF-8 without index, so two runs give byte-identical files.

```python
pool_cols = ["sentence_id", "review_id", "sentence", "v3_label", "n_tl", "n_en", "n_mix", "n_ne",
             "n_univ", "n_unk", "cmi", "switch_points", "mix_bin", "dominant_lang"]
sentences[pool_cols].to_csv(PROCESSED / "candidate-pool.csv", index=False)

flow_df = pd.DataFrame(flow)
flow_df["items_removed"] = flow_df["items_removed"].astype("Int64")
same_unit = flow_df["unit"].isin(["reviews", "sentences"])
assert (flow_df.loc[same_unit, "items_in"] - flow_df.loc[same_unit, "items_removed"] == flow_df.loc[same_unit, "items_out"]).all()
flow_df.to_csv(RESULTS / "pipeline_flow.csv", index=False)
sensitivity.to_csv(RESULTS / "inclusion_sensitivity.csv", index=False)
mix.reset_index().to_csv(RESULTS / "mix_distribution.csv", index=False)
flow_df
```

**Read-out:** _to be filled after the first run (save)._


## Summary

_to be filled after the first run._
