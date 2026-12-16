"""Phase 1 · Practice round for the annotation guidelines (stage 02-corpus-construction / 01-annotation-guidelines).

Tests the Taglish and sentiment guidelines on 50 pool sentences before any real batch goes out. Every
annotator labels every item independently; agreement decides whether the guidelines are ready or
need a revision and a second round. The translation checklist is piloted later, on the first batch
of Phase 3 drafts, because no drafts exist yet. Spec: ``SPEC.md`` in this folder.

Two commands:

    export   draw the 50 items and write one blind workbook per annotator
             in:  data/processed/candidate-pool.csv, the earlier annotation files (exclusions)
             out: data/raw/annotations/keys/practice_key.csv (hidden key, hashed)
                  batches/practice_A{1,2,3}.xlsx (blind workbooks; A3 only if a third person annotates)

    score    score the filled workbooks once they are back
             in:  data/raw/annotations/practice/practice_A*.xlsx (raw, never edited)
             out: results/practice_agreement.csv   κ / raw agreement per pair, α over all annotators
                  results/practice_disagreements.csv  items to discuss at adjudication
                  results/practice_minutes.csv     minutes per task and per item

Run:
    uv run python 02-corpus-construction/01-annotation-guidelines/practice_round.py export
    uv run python 02-corpus-construction/01-annotation-guidelines/practice_round.py score
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from tagenpc.agreement import agreement_table
from tagenpc.annotations import previously_annotated_sentences
from tagenpc.paths import ANNOTATIONS, PROCESSED
from tagenpc.workbook import add_guide_sheet

STAGE = Path(__file__).resolve().parent
SEED = 42
ANNOTATORS = ["A1", "A2", "A3"]
KEY_PATH = ANNOTATIONS / "keys" / "practice_key.csv"
FILLED_DIR = ANNOTATIONS / "practice"

# 50 items, stratified by the detector's label so the rare cases appear: Taglish at every mixing
# level, plus sentences the detector rejected (where missed Taglish and other languages hide).
STRATA = {("taglish", "low"): 10, ("taglish", "mid"): 10, ("taglish", "high"): 10,
          ("pure_en", ""): 12, ("pure_tl", ""): 8}

TAGLISH_LABELS = ["taglish", "pure_en", "pure_tl", "other_lang", "unclear"]
# The label set of SentiTaglish (Cosme & De Leon, 2024), applied per sentence.
SENTIMENT_LABELS = ["positive", "negative", "neutral", "mixed"]
KEY_COLUMNS = {"sentence_id", "detector_label", "mix_bin", "stratum"}

THRESHOLDS = {"taglish": 0.70, "sentiment": 0.60}  # κ gates from the spec


def draw_sample(pool: pd.DataFrame, exclude: set[str]) -> pd.DataFrame:
    """
    Stratified random sample (seed 42), excluding sentences judged in earlier annotation rounds,
    then shuffled so the order reveals nothing about the stratum.
    """
    pool = pool[~pool["sentence"].isin(exclude)]
    parts = []
    for (label, mix_bin), n in STRATA.items():
        stratum = pool[(pool["detector_label"] == label) & (pool["mix_bin"] == mix_bin)]
        parts.append(stratum.sample(n, random_state=SEED).assign(stratum=f"{label}/{mix_bin or '-'}"))
    sample = pd.concat(parts).sample(frac=1, random_state=SEED).reset_index(drop=True)
    sample.insert(0, "item_id", [f"p-{i + 1:03d}" for i in range(len(sample))])
    assert sample["sentence_id"].is_unique
    return sample


def _add_sheet(wb: Workbook, title: str, items: pd.DataFrame, columns: dict[str, list[str] | None]) -> None:
    """A task sheet: item_id, sentence, then one column per field, with dropdowns where labels are fixed."""
    ws = wb.create_sheet(title)
    headers = ["item_id", "sentence", *columns, "notes"]
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="DDDDDD")
    for row in items[["item_id", "sentence"]].itertuples(index=False):
        ws.append([row.item_id, row.sentence] + [None] * (len(columns) + 1))
    last = len(items) + 1
    for j, (name, allowed) in enumerate(columns.items(), start=3):
        col = ws.cell(row=1, column=j).column_letter
        if allowed:
            dv = DataValidation(type="list", formula1='"' + ",".join(allowed) + '"', allow_blank=True)
            ws.add_data_validation(dv)
            dv.add(f"{col}2:{col}{last}")
        ws.column_dimensions[col].width = 14
    ws.column_dimensions["A"].width = 9
    ws.column_dimensions["B"].width = 90
    ws.column_dimensions[ws.cell(row=1, column=len(headers)).column_letter].width = 30
    for r in range(2, last + 1):
        ws.cell(row=r, column=2).alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"


def write_workbook(items: pd.DataFrame, annotator: str, path: Path) -> None:
    """One blind workbook: instructions, the two guides, the Taglish and Sentiment sheets and a time log."""
    wb = Workbook()
    info = wb.active
    info.title = "Instructions"
    for line in [
        f"Practice round · annotator {annotator}",
        "",
        "Work alone. Do not discuss items with the other annotators until adjudication.",
        "1. Read the 'Guide - Taglish' sheet, then fill the 'Taglish' sheet (one label per row).",
        "2. Read the 'Guide - Sentiment' sheet, then fill the 'Sentiment' sheet.",
        "3. Write the minutes each sheet took in the 'Time' sheet.",
        "Use the dropdowns. Put anything unsure or surprising in 'notes'.",
        "Taglish labels: taglish, pure_en, pure_tl, other_lang (mainly Cebuano or another language; removed), unclear.",
        "Sentiment labels: positive, negative, neutral, mixed (both a positive and a negative evaluation).",
    ]:
        info.append([line])
    info.column_dimensions["A"].width = 110
    add_guide_sheet(wb, "Guide - Taglish", STAGE / "taglish_definition.md")
    add_guide_sheet(wb, "Guide - Sentiment", STAGE / "sentiment_guidelines.md")
    _add_sheet(wb, "Taglish", items, {"taglish_label": TAGLISH_LABELS})
    _add_sheet(wb, "Sentiment", items, {"sentiment": SENTIMENT_LABELS})
    time = wb.create_sheet("Time")
    time.append(["task", "minutes"])
    time.append(["taglish", None])
    time.append(["sentiment", None])
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def export(args: argparse.Namespace) -> None:
    """Draw the sample, write the hidden key and the blind workbooks, and check nothing leaks."""
    pool = pd.read_csv(args.pool, keep_default_na=False)
    sample = draw_sample(pool, previously_annotated_sentences())
    KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    sample[["item_id", "sentence_id", "detector_label", "mix_bin", "stratum"]].to_csv(KEY_PATH, index=False)
    for a in ANNOTATORS:
        path = STAGE / "batches" / f"practice_{a}.xlsx"
        write_workbook(sample[["item_id", "sentence"]], a, path)
        for sheet in ("Taglish", "Sentiment"):
            leaked = KEY_COLUMNS & set(pd.read_excel(path, sheet_name=sheet).columns)
            assert not leaked, f"key column leaked into {path.name}/{sheet}: {leaked}"
    print(f"Wrote {KEY_PATH.relative_to(STAGE.parents[1])} and {len(ANNOTATORS)} workbooks in batches/")
    print(sample["stratum"].value_counts().to_string())


def _read_filled(path: Path) -> tuple[pd.DataFrame, dict[str, float]]:
    """One annotator's labels (one row per item) and their minutes per task."""
    tag = pd.read_excel(path, sheet_name="Taglish", dtype=str)
    sent = pd.read_excel(path, sheet_name="Sentiment", dtype=str)
    if "sentiment" not in sent.columns:  # a workbook from the earlier 5-point export
        sent["sentiment"] = [_from_five_point(s, m) for s, m in zip(sent["sentiment_5"], sent["mixed"])]
    labels = tag[["item_id", "taglish_label"]].merge(sent[["item_id", "sentiment"]], on="item_id")
    for c in labels.columns[1:]:
        labels[c] = labels[c].str.strip().str.lower()
    time = pd.read_excel(path, sheet_name="Time")
    return labels, dict(zip(time["task"], pd.to_numeric(time["minutes"], errors="coerce")))


def _from_five_point(score, mixed) -> str | None:
    """
    Convert an answer from the earlier workbook (1–5 score + mixed flag) to the four labels:
    mixed = 1 → mixed, otherwise 1–2 → negative, 3 → neutral, 4–5 → positive.
    """
    if pd.isna(score):
        return None
    if str(mixed).replace(".0", "") == "1":
        return "mixed"
    return {"1": "negative", "2": "negative", "3": "neutral", "4": "positive", "5": "positive"}.get(str(score).replace(".0", ""))


def score(args: argparse.Namespace) -> None:
    """Agreement per task, the items to adjudicate and the measured minutes."""
    files = sorted(args.filled.glob("practice_A*.xlsx"))
    assert len(files) >= 2, f"need at least two filled workbooks in {args.filled}"
    read = {f.stem.split("_")[-1]: _read_filled(f) for f in files}
    labels = {a: lab.set_index("item_id") for a, (lab, _) in read.items()}
    items = sorted(set.intersection(*(set(l.index) for l in labels.values())))

    def col(name, fn=None):
        return {a: [fn(v) if fn else v for v in l.loc[items, name]] for a, l in labels.items()}

    is_taglish = lambda v: None if pd.isna(v) else str(v == "taglish")  # noqa: E731
    tables = [
        agreement_table(col("taglish_label"), "taglish (5 labels)"),
        agreement_table(col("taglish_label", is_taglish), "taglish"),
        agreement_table(col("sentiment"), "sentiment"),
        agreement_table(col("sentiment", lambda v: None if pd.isna(v) else str(v == "mixed")), "sentiment: mixed vs not"),
    ]
    agreement = pd.concat(tables, ignore_index=True).round(3)
    results = args.results
    results.mkdir(parents=True, exist_ok=True)
    agreement.to_csv(results / "practice_agreement.csv", index=False)

    wide = pd.concat({a: l.loc[items] for a, l in labels.items()}, axis=1)
    differs = pd.Series(False, index=items)
    for field in ("taglish_label", "sentiment"):
        differs |= wide.xs(field, axis=1, level=1).nunique(axis=1, dropna=False) > 1
    key = pd.read_csv(KEY_PATH, keep_default_na=False).set_index("item_id")
    sentences = pd.read_excel(files[0], sheet_name="Taglish").set_index("item_id")["sentence"]
    disagreements = wide[differs.to_numpy()]
    disagreements.columns = [f"{a}_{f}" for a, f in disagreements.columns]
    disagreements.insert(0, "sentence", sentences.loc[disagreements.index])
    disagreements = disagreements.join(key[["detector_label"]])
    disagreements.to_csv(results / "practice_disagreements.csv")

    minutes = pd.DataFrame([{"annotator": a, "task": t, "minutes": m, "per_item_seconds": round(60 * m / len(items), 1)}
                            for a, (_, mins) in read.items() for t, m in mins.items() if not np.isnan(m)])
    minutes.to_csv(results / "practice_minutes.csv", index=False)

    print(agreement.to_string(index=False), "\n")
    for task, gate in THRESHOLDS.items():
        pairs = agreement[(agreement["task"] == task) & (agreement["pair"] != "all")]
        verdict = "PASS" if (pairs["kappa"] >= gate).all() else "REVISE (log in CHANGELOG.md, run a 30-item round)"
        print(f"{task}: min κ {pairs['kappa'].min():.3f} vs gate {gate} → {verdict}")
    print(f"\n{int(differs.sum())} of {len(items)} items differ → results/practice_disagreements.csv")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    exp = sub.add_parser("export", help="draw the sample and write the blind workbooks")
    exp.add_argument("--pool", type=Path, default=PROCESSED / "candidate-pool.csv")
    sc = sub.add_parser("score", help="score the filled workbooks")
    sc.add_argument("--filled", type=Path, default=FILLED_DIR, help="folder of filled workbooks")
    sc.add_argument("--results", type=Path, default=STAGE / "results", help="folder for the agreement tables")
    args = parser.parse_args()
    {"export": export, "score": score}[args.command](args)


if __name__ == "__main__":
    main()
