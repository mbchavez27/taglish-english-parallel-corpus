"""Phase 2 · Detector validation scores (stage 02-corpus-construction / 02-detector-validation).

Turns the filled annotator workbooks into adjudicated gold, then estimates the frozen detector's
Taglish precision, recall and F1 on the pool with stratified-bootstrap CIs, breaks its errors down,
and scores the ablation variants, the inclusion-rule sensitivity and the token-LID baselines against
the same gold. Spec: ``SPEC.md`` in this folder.

Two commands, run in order:

    adjudicate  agreement, control catch rates and the items the adjudicator must decide
                in:  data/raw/annotations/detector_validation/A*.xlsx (raw, never edited)
                     data/raw/annotations/keys/detector_validation_key.csv
                out: results/detector_agreement.csv      κ / raw agreement / PABAK per pair, α
                     results/detector_controls.csv       control catch rate per annotator
                     results/detector_disagreements.csv  overlap items the annotators split on;
                         the adjudicator fills `adjudicated_label` and saves the file as
                         data/raw/annotations/detector_validation/adjudication.csv
                     results/detector_minutes.csv        minutes and seconds per label

    score       gold, metrics, errors, ablation, baselines
                in:  the same, plus adjudication.csv (when there were disagreements),
                     data/processed/candidate-pool.csv, and (optional) the frozen baseline tokens
                     data/interim/detector_baseline_tokens.csv from baselines.py
                out: data/processed/detector_gold.csv
                     results/detector_validation.csv   precision / recall / F1 / est. FN with 95% CIs
                     results/detector_strata.csv       Taglish rate per stratum (Wilson CIs)
                     results/detector_errors.csv       every FP and FN, error type pre-filled
                     results/detector_error_counts.csv errors by type
                     results/detector_ablation.csv     each variant vs the full detector (paired)
                     results/detector_baselines.csv    GlotLID / fastText vs the full detector

Run:
    uv run python 02-corpus-construction/02-detector-validation/evaluate.py adjudicate
    uv run python 02-corpus-construction/02-detector-validation/evaluate.py score
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from tagenpc.agreement import agreement_table
from tagenpc.detector import MIX, NE, TL, EN, UNK, label_counts, label_from_counts, tag_tokens
from tagenpc.evaluation import paired_difference, stratified_prf
from tagenpc.paths import ANNOTATIONS, INTERIM, PROCESSED
from tagenpc.preprocessing import lid_text

STAGE = Path(__file__).resolve().parent
KEY_PATH = ANNOTATIONS / "keys" / "detector_validation_key.csv"
FILLED_DIR = ANNOTATIONS / "detector_validation"
ADJUDICATION = FILLED_DIR / "adjudication.csv"
GOLD_PATH = PROCESSED / "detector_gold.csv"
BASELINE_TOKENS = INTERIM / "detector_baseline_tokens.csv"

TAGLISH_LABELS = ["taglish", "pure_en", "pure_tl", "other_lang", "unclear"]
CONTROL_GATE = 0.90
RATIO_MIN = 0.20          # the "each language ≥ 20%" rule, as in Phase 0
N_BOOT = 10_000

# Ablation variants: keyword arguments for tag_tokens, and the k of the inclusion rule
# ("ratio" = each language ≥ 20% of its TL + EN tokens).
VARIANTS = {
    "no lexicon": ({"use_lexicon": False}, 1),
    "no affix tier": ({"use_affixes": False}, 1),
    "no langid": ({"use_langid": False}, 1),
    "no MIX": ({"use_mix": False}, 1),
    "no NE": ({"use_ne": False}, 1),
    "langid on 2–3-letter tokens": ({"min_langid_len": 2}, 1),
    "k = 2": ({}, 2),
    "k = 3": ({}, 3),
    "each language ≥ 20%": ({}, "ratio"),
}


# --- reading ---------------------------------------------------------------------------------

def read_filled(folder: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Every annotator's labels in long form (item_id, annotator, label, notes) and their minutes.
    Labels are lowercased; anything outside the five labels stops the run.
    """
    files = sorted(folder.glob("A*.xlsx"))
    if len(files) < 2:
        raise SystemExit(f"need at least two filled workbooks (A1.xlsx, A2.xlsx…) in {folder}")
    labels, minutes = [], []
    for f in files:
        sheet = pd.read_excel(f, sheet_name="Taglish", dtype=str)
        sheet["label"] = sheet["label"].str.strip().str.lower()
        labels.append(sheet[["item_id", "label", "notes"]].assign(annotator=f.stem))
        t = pd.read_excel(f, sheet_name="Time")
        minutes.append({"annotator": f.stem, "minutes": pd.to_numeric(t["minutes"], errors="coerce").sum(),
                        "labels": int(sheet["label"].notna().sum())})
    long = pd.concat(labels, ignore_index=True)
    bad = set(long["label"].dropna()) - set(TAGLISH_LABELS)
    if bad:
        raise SystemExit(f"unknown labels in the workbooks: {sorted(bad)}")
    return long, pd.DataFrame(minutes)


def read_key() -> pd.DataFrame:
    key = pd.read_csv(KEY_PATH, keep_default_na=False)
    key["is_control"] = key["is_control"].astype(str) == "True"
    key["overlap"] = key["overlap"].astype(str) == "True"
    return key


def _wide(long: pd.DataFrame) -> pd.DataFrame:
    """One row per item, one column per annotator (NaN where the item was not theirs or left blank)."""
    return long.pivot(index="item_id", columns="annotator", values="label")


def _pabak(a: pd.Series, b: pd.Series) -> float:
    """Prevalence-adjusted bias-adjusted κ for a binary task: 2 · raw agreement − 1."""
    keep = a.notna() & b.notna()
    return float(2 * (a[keep] == b[keep]).mean() - 1) if keep.any() else float("nan")


# --- adjudicate ------------------------------------------------------------------------------

def agreement(wide: pd.DataFrame, key: pd.DataFrame) -> pd.DataFrame:
    """κ, raw agreement and α on the overlap items (controls excluded), 5 labels and Taglish vs not, plus PABAK."""
    ids = key.loc[key["overlap"] & ~key["is_control"], "item_id"]
    w = wide.reindex(ids)
    five = {a: w[a].tolist() for a in w.columns}
    binary = {a: [None if pd.isna(v) else str(v == "taglish") for v in w[a]] for a in w.columns}
    table = pd.concat([agreement_table(five, "taglish (5 labels)"), agreement_table(binary, "taglish vs not")],
                      ignore_index=True)
    table["pabak"] = np.nan
    for i, row in table[(table["task"] == "taglish vs not") & (table["pair"] != "all")].iterrows():
        x, y = row["pair"].split("-")
        table.loc[i, "pabak"] = _pabak(pd.Series(binary[x]), pd.Series(binary[y]))
    return table.round(3)


def control_catch(long: pd.DataFrame, key: pd.DataFrame) -> pd.DataFrame:
    """Share of each annotator's controls they labelled as the known answer (blank counts as a miss)."""
    ctrl = key.loc[key["is_control"], ["item_id", "control_answer"]]
    merged = long.merge(ctrl, on="item_id")
    out = merged.groupby("annotator").apply(
        lambda g: pd.Series({"controls": len(g), "caught": int((g["label"] == g["control_answer"]).sum())}),
        include_groups=False)
    out["catch_rate"] = (out["caught"] / out["controls"]).round(3)
    out["pass"] = out["catch_rate"] >= CONTROL_GATE
    return out.reset_index()


def resolve(wide: pd.DataFrame, key: pd.DataFrame) -> pd.DataFrame:
    """
    Each non-control item's label where the annotators settle it: the single annotator's label, or
    the majority on an overlap item. ``label`` is NaN where the adjudicator must decide.
    """
    items = key.loc[~key["is_control"]].set_index("item_id")
    rows = []
    for item_id in items.index:
        given = wide.loc[item_id].dropna() if item_id in wide.index else pd.Series(dtype=object)
        if given.empty:
            rows.append({"item_id": item_id, "label": np.nan, "source": "missing"})
            continue
        counts = given.value_counts()
        if len(given) == 1:
            rows.append({"item_id": item_id, "label": given.iloc[0], "source": "single"})
        elif counts.iloc[0] > len(given) / 2 and (len(counts) == 1 or counts.iloc[0] > counts.iloc[1]):
            rows.append({"item_id": item_id, "label": counts.index[0],
                         "source": "agreed" if len(counts) == 1 else "majority"})
        else:
            rows.append({"item_id": item_id, "label": np.nan, "source": "adjudicate"})
    return pd.DataFrame(rows).set_index("item_id")


def adjudicate(args: argparse.Namespace) -> None:
    """Agreement, control catch rates, minutes, and the adjudication sheet."""
    long, minutes = read_filled(args.filled)
    key = read_key()
    wide = _wide(long)
    results = args.results
    results.mkdir(parents=True, exist_ok=True)

    table = agreement(wide, key)
    table.to_csv(results / "detector_agreement.csv", index=False)
    catch = control_catch(long, key)
    catch.to_csv(results / "detector_controls.csv", index=False)
    minutes["seconds_per_label"] = (60 * minutes["minutes"] / minutes["labels"]).round(1)
    minutes.to_csv(results / "detector_minutes.csv", index=False)

    resolved = resolve(wide, key)
    todo = resolved[resolved["source"] == "adjudicate"].index
    sheet = wide.loc[todo].add_suffix("_label")
    sentences = pd.concat([pd.read_excel(f, sheet_name="Taglish").set_index("item_id")["sentence"]
                           for f in sorted(args.filled.glob("A*.xlsx"))])
    sentences = sentences[~sentences.index.duplicated()]
    sheet.insert(0, "sentence", sentences.reindex(sheet.index))
    notes = long.dropna(subset=["notes"]).groupby("item_id")["notes"].apply(lambda s: " | ".join(s))
    sheet["notes"] = notes.reindex(sheet.index)
    sheet["adjudicated_label"] = ""
    sheet.to_csv(results / "detector_disagreements.csv")

    missing = resolved.index[resolved["source"] == "missing"]
    print(table.to_string(index=False), "\n")
    print(catch.to_string(index=False), "\n")
    print(minutes.to_string(index=False), "\n")
    if len(missing):
        print(f"WARNING: {len(missing)} items have no label from anyone, e.g. {list(missing[:5])}")
    print(f"{len(todo)} items to adjudicate → results/detector_disagreements.csv; save the filled copy as "
          f"{args.filled / ADJUDICATION.name}")


# --- score -----------------------------------------------------------------------------------

def build_gold(args: argparse.Namespace, pool: pd.DataFrame) -> pd.DataFrame:
    """Adjudicated gold: one row per non-control item, with the detector label and stratum from the key."""
    long, _ = read_filled(args.filled)
    key = read_key()
    resolved = resolve(_wide(long), key)
    todo = resolved["source"] == "adjudicate"
    if todo.any():
        if not args.adjudication.exists():
            raise SystemExit(f"{int(todo.sum())} items need adjudication: run `adjudicate`, then save {args.adjudication}")
        adj = pd.read_csv(args.adjudication, keep_default_na=False).set_index("item_id")["adjudicated_label"]
        adj = adj.str.strip().str.lower()
        decided = adj.reindex(resolved.index[todo])
        undecided = decided.index[decided.isna() | (decided == "")]
        if len(undecided):
            raise SystemExit(f"{len(undecided)} items still undecided in {args.adjudication.name}, e.g. {list(undecided[:5])}")
        bad = set(decided) - set(TAGLISH_LABELS)
        if bad:
            raise SystemExit(f"unknown adjudicated labels: {sorted(bad)}")
        resolved.loc[todo, "label"] = decided
        resolved.loc[todo, "source"] = "adjudicated"
    missing = resolved.index[resolved["source"] == "missing"]
    if len(missing):
        raise SystemExit(f"{len(missing)} items have no label, e.g. {list(missing[:5])}")

    gold = key.loc[~key["is_control"], ["item_id", "sentence_id", "detector_label", "stratum", "overlap"]]
    gold = gold.merge(resolved.rename(columns={"label": "gold_label"}), left_on="item_id", right_index=True)
    gold = gold.merge(pool[["sentence_id", "sentence"]], on="sentence_id")
    gold["gold_taglish"] = gold["gold_label"] == "taglish"
    return gold.sort_values("item_id").reset_index(drop=True)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def metrics(gold: pd.DataFrame, sizes: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Stratum-weighted precision / recall / F1 / estimated FN with CIs, and the Taglish rate per stratum."""
    pred = (gold["detector_label"] == "taglish").to_numpy()
    est = stratified_prf(pred, gold["gold_taglish"].to_numpy(), gold["stratum"].to_numpy(), sizes, n_boot=N_BOOT)
    rows = [{"metric": m, "estimate": est[m], "ci_low": est[f"{m}_ci_low"], "ci_high": est[f"{m}_ci_high"]}
            for m in ("precision", "recall", "f1")]
    rows.append({"metric": "est_false_negatives", "estimate": est["est_fn"],
                 "ci_low": est["est_fn_ci_low"], "ci_high": est["est_fn_ci_high"]})
    rows.append({"metric": "est_false_positives", "estimate": est["est_fp"], "ci_low": np.nan, "ci_high": np.nan})
    rows.append({"metric": "gold_items", "estimate": len(gold), "ci_low": np.nan, "ci_high": np.nan})
    strata = []
    for s, g in gold.groupby("stratum"):
        k, n = int(g["gold_taglish"].sum()), len(g)
        lo, hi = wilson(k, n)
        strata.append({"stratum": s, "pool_size": int(sizes.get(s, 0)), "gold_items": n, "gold_taglish": k,
                       "taglish_rate": k / n, "ci_low": lo, "ci_high": hi,
                       **{f"gold_{lab}": int((g["gold_label"] == lab).sum()) for lab in TAGLISH_LABELS}})
    return pd.DataFrame(rows).round(4), pd.DataFrame(strata).round(4)


def _tags(sentence: str, **opts) -> list[tuple[str, str]]:
    return tag_tokens(lid_text(sentence), **opts)


def suggest_error_type(row: pd.Series) -> str:
    """
    A first guess at the error type from the gold label and the tokens; the authors confirm or
    change it. Blank where no rule applies.
    """
    labs = [lab for _, lab in row["tags"]]
    if row["gold_label"] == "other_lang":
        return "other language"
    if row["kind"] == "FN" and NE in labs:
        return "named entity"
    if row["kind"] == "FN" and UNK in labs:
        return "short token"
    if row["kind"] == "FP" and MIX in labs:
        return "loanword"
    return ""


def errors(gold: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every false positive and false negative with its tokens and a suggested type, and counts by type."""
    pred = gold["detector_label"] == "taglish"
    err = gold[pred != gold["gold_taglish"]].copy()
    err["kind"] = np.where(pred[err.index], "FP", "FN")
    err["tags"] = err["sentence"].map(_tags)
    err["tokens"] = err["tags"].map(lambda t: " ".join(f"{w}/{lab}" for w, lab in t))
    err["error_type"] = err.apply(suggest_error_type, axis=1)
    err["error_type_final"] = ""
    err = err[["item_id", "kind", "sentence", "detector_label", "gold_label", "tokens", "error_type", "error_type_final"]]
    # When the authors have filled error_type_final in a copy under data/raw, count from it.
    tagged = FILLED_DIR / "errors_tagged.csv"
    source = err
    if tagged.exists():
        source = pd.read_csv(tagged, keep_default_na=False)
        source["error_type"] = source["error_type_final"].where(source["error_type_final"] != "", source["error_type"])
    counts = (source.assign(error_type=source["error_type"].replace("", "untagged"))
              .groupby(["kind", "error_type"]).size().rename("count").reset_index())
    return err, counts


def variant_labels(sentences: pd.Series, opts: dict, k) -> np.ndarray:
    """Taglish-or-not for each sentence under one detector variant."""
    out = []
    for s in sentences:
        c = label_counts(_tags(s, **opts))
        if k == "ratio":
            tl, en = c[TL] + c[MIX], c[EN] + c[MIX]
            out.append(min(tl, en) >= 1 and min(tl, en) / max(tl + en, 1) >= RATIO_MIN)
        else:
            out.append(label_from_counts(c, k=k) == "taglish")
    return np.array(out)


def compare(gold: pd.DataFrame, sizes: pd.Series, variants: dict[str, np.ndarray]) -> pd.DataFrame:
    """Each variant's own P / R / F1 and its paired difference from the full detector, with CIs."""
    full = (gold["detector_label"] == "taglish").to_numpy()
    g, strata = gold["gold_taglish"].to_numpy(), gold["stratum"].to_numpy()
    rows = []
    for name, pred in variants.items():
        own = stratified_prf(pred, g, strata, sizes, n_boot=N_BOOT)
        diff = paired_difference(full, pred, g, strata, sizes, n_boot=N_BOOT)
        rows.append({"variant": name, "precision": own["precision"], "recall": own["recall"], "f1": own["f1"],
                     "est_taglish_in_pool": own["est_tp"] + own["est_fp"], **diff})
    return pd.DataFrame(rows).round(4)


def baselines(gold: pd.DataFrame) -> dict[str, np.ndarray]:
    """
    Token-level LID baselines with the same rule (≥ 1 Tagalog and ≥ 1 English token), from the
    frozen token predictions written by ``baselines.py``. Empty when they have not been run.
    """
    if not BASELINE_TOKENS.exists():
        return {}
    tok = pd.read_csv(BASELINE_TOKENS, keep_default_na=False)
    out = {}
    for system, t in tok.groupby("system"):
        per = t.groupby("sentence_id")["lang"].agg(lambda s: {"tl", "en"} <= set(s))
        out[system] = gold["sentence_id"].map(per).fillna(False).to_numpy(dtype=bool)
    return out


def score(args: argparse.Namespace) -> None:
    """Gold, metrics with CIs, errors, ablation and baselines."""
    pool = pd.read_csv(args.pool, keep_default_na=False)
    sizes = pool["detector_label"].value_counts()
    gold = build_gold(args, pool)
    GOLD_PATH.parent.mkdir(parents=True, exist_ok=True)
    gold.drop(columns=["sentence"]).merge(pool[["sentence_id", "sentence"]], on="sentence_id").to_csv(GOLD_PATH, index=False)

    results = args.results
    results.mkdir(parents=True, exist_ok=True)
    overall, strata = metrics(gold, sizes)
    overall.to_csv(results / "detector_validation.csv", index=False)
    strata.to_csv(results / "detector_strata.csv", index=False)
    err, counts = errors(gold)
    err.to_csv(results / "detector_errors.csv", index=False)
    counts.to_csv(results / "detector_error_counts.csv", index=False)

    variants = {name: variant_labels(gold["sentence"], opts, k) for name, (opts, k) in VARIANTS.items()}
    ablation = compare(gold, sizes, variants)
    ablation.to_csv(results / "detector_ablation.csv", index=False)
    base = baselines(gold)
    if base:
        compare(gold, sizes, base).to_csv(results / "detector_baselines.csv", index=False)

    print(f"Gold: {len(gold)} items → {GOLD_PATH.name}")
    print(gold["source"].value_counts().to_string(), "\n")
    print(overall.to_string(index=False), "\n")
    print(strata[["stratum", "pool_size", "gold_items", "taglish_rate", "ci_low", "ci_high"]].to_string(index=False), "\n")
    print(counts.to_string(index=False), "\n")
    print(ablation[["variant", "precision", "recall", "f1", "delta_f1", "delta_f1_ci_low", "delta_f1_ci_high"]]
          .to_string(index=False))
    print("\nBaselines: " + (", ".join(base) if base else "not run (baselines.py writes the frozen tokens)"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--filled", type=Path, default=FILLED_DIR, help="folder of filled workbooks")
    parser.add_argument("--results", type=Path, default=STAGE / "results")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("adjudicate", help="agreement, control catch rates and the adjudication sheet")
    sc = sub.add_parser("score", help="gold, metrics, errors, ablation and baselines")
    sc.add_argument("--pool", type=Path, default=PROCESSED / "candidate-pool.csv")
    sc.add_argument("--adjudication", type=Path, default=ADJUDICATION)
    args = parser.parse_args()
    {"adjudicate": adjudicate, "score": score}[args.command](args)


if __name__ == "__main__":
    main()
