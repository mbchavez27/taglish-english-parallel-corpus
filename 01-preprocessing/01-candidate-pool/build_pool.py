"""Phase 0 · Build the candidate pool (stage 01-preprocessing / 01-candidate-pool).

Turns the provided Shopee reviews into the candidate pool: every 5–25-word sentence that could enter
the corpus, with its token-level language labels, a Taglish label and a description of how it
mixes Tagalog and English. These are steps 1–4 of the pipeline in ``PLAN.md``; the spec is
``01-preprocessing/01-candidate-pool/SPEC.md``.

Inputs:
    data/raw/shopee_reviews.xlsx                  the provided reviews (column ``comment``)

Outputs:
    data/processed/candidate-pool.csv             one row per sentence (hashed)
    results/pipeline_flow.csv                     items in, removed and out per step: the paper's flow table
    results/inclusion_sensitivity.csv             Taglish counts at k = 1, 2, 3 and under the 20% ratio rule
    results/mix_distribution.csv                  mix_bin × dominant_lang counts of the Taglish sentences

Run:
    uv run python 01-preprocessing/01-candidate-pool/build_pool.py

Every step is deterministic (nothing is sampled, and ``langid`` is restricted to Tagalog and
English), so two runs write byte-identical files; ``make verify`` checks them against
``checksums.sha256``. The figure is made separately by ``plot_cmi.py``.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tagenpc import cmi as mixing
from tagenpc.detector import label_counts, label_from_counts, tag_tokens
from tagenpc.paths import PROCESSED, RAW
from tagenpc.preprocessing import (
    MAX_WORDS, MIN_WORDS, clean_reviews, drop_exact_duplicates, filter_length, lid_text,
    near_duplicate_key, split_sentences,
)

STAGE = Path(__file__).resolve().parent
K = 1              # inclusion threshold: at least K Tagalog and K English tokens
RATIO_MIN = 0.20   # the stricter "each language ≥ 20%" rule, reported for sensitivity only
POOL_COLUMNS = [
    "sentence_id", "review_id", "sentence", "detector_label", "n_tl", "n_en", "n_mix", "n_ne",
    "n_univ", "n_unk", "cmi", "switch_points", "mix_bin", "dominant_lang",
]


class FlowLog:
    """The paper's flow table: one row per step. ``items_removed`` is derived, so in − removed = out."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def step(self, step: str, unit: str, items_in: int, items_out: int, reason: str) -> None:
        self.rows.append({"step": step, "unit": unit, "items_in": items_in,
                          "items_removed": items_in - items_out, "items_out": items_out, "reason": reason})

    def unit_change(self, step: str, unit: str, items_in: int, items_out: int) -> None:
        self.rows.append({"step": step, "unit": unit, "items_in": items_in,
                          "items_removed": np.nan, "items_out": items_out, "reason": "unit change"})

    def table(self) -> pd.DataFrame:
        df = pd.DataFrame(self.rows)
        df["items_removed"] = df["items_removed"].astype("Int64")
        same_unit = df["unit"].isin(["reviews", "sentences"])
        assert (df.loc[same_unit, "items_in"] - df.loc[same_unit, "items_removed"]
                == df.loc[same_unit, "items_out"]).all(), "flow table does not balance"
        return df


def load_raw(path: Path) -> pd.Series:
    """The provided reviews' text column. The ``rating`` column is empty, so only text is used."""
    return pd.read_excel(path)["comment"]


def clean_and_split(raw: pd.Series, flow: FlowLog) -> pd.DataFrame:
    """
    Step 1a–c: clean every review, split it into sentences and keep 5–25-word sentences.

    ``clean_reviews`` repairs encoding, normalizes Unicode (NFKC) and HTML entities, and strips
    Shopee's template fields, URLs, emails, @mentions, emoji and emoticons. ``Design:`` and
    ``Pack:`` are ordinary words too, so they are removed only at the start of a line, where Shopee
    puts them. Reviews of ≤ 2 or ≥ 1,000 characters and duplicate reviews are dropped. NLTK punkt
    splits reviews into sentences; 5–25 words keeps sentences long enough to translate and short
    enough to annotate.
    """
    reviews = clean_reviews(raw)
    flow.step("clean reviews", "reviews", len(raw), len(reviews),
              "empty after cleaning (≤ 2 chars), over-long (≥ 1,000 chars) or exact duplicate review")
    sentences = split_sentences(reviews)
    flow.unit_change("split into sentences", "reviews → sentences", len(reviews), len(sentences))
    n_before = len(sentences)
    sentences = filter_length(sentences, MIN_WORDS, MAX_WORDS)
    flow.step("length filter", "sentences", n_before, len(sentences),
              f"fewer than {MIN_WORDS} or more than {MAX_WORDS} words")
    return sentences


def deduplicate(sentences: pd.DataFrame, flow: FlowLog) -> pd.DataFrame:
    """
    Step 1d–e: drop exact, then near-duplicate sentences (first occurrence wins).

    The same sentence appears in many reviews ("Thank you seller!"). Near-duplicates share a key of
    lowercase letters and spaces only, so "All Goods in the hood !" and "All goods in the hood"
    count once; without this they would inflate the pool and could leak across train/test.
    """
    n_before = len(sentences)
    sentences = drop_exact_duplicates(sentences)
    flow.step("exact duplicates", "sentences", n_before, len(sentences), "identical to an earlier sentence")
    n_before = len(sentences)
    keys = sentences["sentence"].map(near_duplicate_key)
    sentences = sentences[~keys.duplicated()].reset_index(drop=True)
    flow.step("near-duplicates", "sentences", n_before, len(sentences),
              "same text once case, punctuation and digits are removed")
    return sentences


def assign_ids(sentences: pd.DataFrame) -> pd.DataFrame:
    """
    Step 1f: stable IDs. ``sentence_id = s-00000…`` in pool order; ``review_id = r-00000…`` in order of
    first appearance. Every later file joins on ``sentence_id``, and ``review_id`` keeps sentences
    from one review in the same split.
    """
    sentences = sentences.copy()
    sentences["sentence_id"] = [f"s-{i:05d}" for i in range(len(sentences))]
    review_order = {r: j for j, r in enumerate(pd.unique(sentences["source_review_id"]))}
    sentences["review_id"] = sentences["source_review_id"].map(lambda r: f"r-{review_order[r]:05d}")
    assert sentences["sentence_id"].is_unique
    assert sentences.groupby("review_id")["source_review_id"].nunique().eq(1).all()
    return sentences


def label_tokens(sentences: pd.DataFrame) -> tuple[pd.DataFrame, list[list[str]]]:
    """
    Step 2: token-level language ID on a lowercased, number-masked copy of each sentence.

    ``tag_tokens`` gives every token one label, earliest rule first: ``UNIV`` (numbers, the mask),
    ``NE`` (reviewed brand list), ``MIX`` (Tagalog affix on an English root), ``TL``/``EN`` (lexicon →
    affixes → langid), else ``UNK``. Most ``UNK`` tokens are 2–3-letter words the tiers skip because
    langid returns the same score for every short string. Returns the per-label counts and each
    sentence's label sequence.
    """
    tags = [tag_tokens(lid_text(s)) for s in sentences["sentence"]]
    counts = pd.DataFrame([label_counts(t) for t in tags])
    counts.columns = [f"n_{c.lower()}" for c in counts.columns]
    return pd.concat([sentences, counts], axis=1), [[lab for _, lab in t] for t in tags]


def label_sentences(sentences: pd.DataFrame, flow: FlowLog) -> pd.DataFrame:
    """
    Step 3: a sentence is ``taglish`` with at least K = 1 Tagalog and one English token (``MIX`` counts
    toward both). k = 1 keeps single-word insertions, the commonest form of Taglish; human
    ``not_taglish`` judgements later remove the false positives. Every sentence stays in the pool
    with its label, so Phase 2 can sample the rejected ones to measure recall.
    """
    sentences = sentences.copy()
    count_cols = {"TL": "n_tl", "EN": "n_en", "MIX": "n_mix", "NE": "n_ne", "UNIV": "n_univ", "UNK": "n_unk"}
    rows = sentences[list(count_cols.values())].to_dict("records")
    sentences["detector_label"] = [label_from_counts({lab: r[col] for lab, col in count_cols.items()}, k=K)
                                   for r in rows]
    n_taglish = int((sentences["detector_label"] == "taglish").sum())
    flow.step("not Taglish", "sentences", len(sentences), n_taglish,
              f"fewer than k = {K} Tagalog or English tokens (pure_tl, pure_en, undetermined)")
    return sentences


def inclusion_sensitivity(sentences: pd.DataFrame) -> pd.DataFrame:
    """
    Step 3b: how many sentences each inclusion rule keeps: k = 1, 2, 3 and the stricter ratio rule
    (each language ≥ 20% of its lexical tokens). Precision and recall per rule come from Phase 2.
    """
    n_tl = (sentences["n_tl"] + sentences["n_mix"]).to_numpy()
    n_en = (sentences["n_en"] + sentences["n_mix"]).to_numpy()
    rules = {f"k = {k}": (lambda tl, en, k=k: np.minimum(tl, en) >= k) for k in (1, 2, 3)}
    rules["each language ≥ 20%"] = lambda tl, en: (
        (np.minimum(tl, en) >= 1) & (np.minimum(tl, en) / np.maximum(tl + en, 1) >= RATIO_MIN))
    rows = []
    for name, rule in rules.items():
        kept = rule(n_tl, n_en)
        rows.append({"rule": name, "taglish_sentences": int(kept.sum()), "share_of_pool": round(kept.mean(), 4)})
    return pd.DataFrame(rows)


def describe_mixing(sentences: pd.DataFrame, labels: list[list[str]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Step 4: CMI (Das & Gambäck 2014; 0 = one language, 50 = even split), switch points, dominant
    language and, for Taglish sentences, ``mix_bin`` (low < 20 ≤ mid < 40 ≤ high). Phase 3 stratifies
    its test set by ``mix_bin``. Returns the pool and the mix_bin × dominant_lang table.
    """
    sentences = sentences.copy()
    sentences["cmi"] = [mixing.cmi(l) for l in labels]
    sentences["switch_points"] = [mixing.switch_points(l) for l in labels]
    sentences["dominant_lang"] = [mixing.dominant_lang(l) for l in labels]
    is_taglish = sentences["detector_label"] == "taglish"
    sentences["mix_bin"] = np.where(is_taglish, sentences["cmi"].map(mixing.mix_bin), "")
    mix = (sentences[is_taglish].groupby(["mix_bin", "dominant_lang"]).size()
           .unstack(fill_value=0).reindex(["low", "mid", "high"]))
    mix["total"] = mix.sum(axis=1)
    mix["share"] = (mix["total"] / mix["total"].sum()).round(4)
    return sentences, mix


def save_outputs(pool: pd.DataFrame, flow: pd.DataFrame, sensitivity: pd.DataFrame, mix: pd.DataFrame,
                 out: Path, results: Path) -> None:
    """Write UTF-8 CSVs without an index, so two runs give byte-identical files."""
    out.parent.mkdir(parents=True, exist_ok=True)
    results.mkdir(parents=True, exist_ok=True)
    pool[POOL_COLUMNS].to_csv(out, index=False)
    flow.to_csv(results / "pipeline_flow.csv", index=False)
    sensitivity.to_csv(results / "inclusion_sensitivity.csv", index=False)
    mix.reset_index().to_csv(results / "mix_distribution.csv", index=False)


def print_summary(raw_n: int, pool: pd.DataFrame, flow: pd.DataFrame, sensitivity: pd.DataFrame, mix: pd.DataFrame) -> None:
    """The run's read-out: the flow table, labels, inclusion sensitivity and mix bins."""
    with pd.option_context("display.width", 160, "display.max_colwidth", 60):
        print(f"Raw reviews: {raw_n:,}\n")
        print(flow.drop(columns="reason").to_string(index=False), "\n")
        print(pool["detector_label"].value_counts().to_string(), "\n")
        print(sensitivity.to_string(index=False), "\n")
        print(mix.to_string())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--raw", type=Path, default=RAW / "shopee_reviews.xlsx", help="provided reviews (.xlsx)")
    parser.add_argument("--out", type=Path, default=PROCESSED / "candidate-pool.csv", help="candidate pool CSV")
    parser.add_argument("--results", type=Path, default=STAGE / "results", help="folder for the result tables")
    args = parser.parse_args()

    flow = FlowLog()
    raw = load_raw(args.raw)
    sentences = clean_and_split(raw, flow)
    sentences = assign_ids(deduplicate(sentences, flow))
    sentences, labels = label_tokens(sentences)
    sentences = label_sentences(sentences, flow)
    sensitivity = inclusion_sensitivity(sentences)
    pool, mix = describe_mixing(sentences, labels)
    flow_table = flow.table()
    save_outputs(pool, flow_table, sensitivity, mix, args.out, args.results)
    print_summary(len(raw), pool, flow_table, sensitivity, mix)


if __name__ == "__main__":
    main()
