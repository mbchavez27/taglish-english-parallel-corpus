"""Phase 2 · Sample for detector validation (stage 02-corpus-construction / 02-detector-validation).

Draws a stratified random sample of the candidate pool for annotators to judge as Taglish or not,
so the frozen detector's precision and recall can be estimated with CIs. Strata are the detector's
sentence labels; the accepted stratum gets a fixed share for precision and the rejected strata share
the rest by Neyman allocation, for recall. Known-answer controls and an overlap for agreement are
planted, items are shuffled, and nothing in a workbook reveals the detector's label. Spec:
``SPEC.md`` in this folder.

Two commands, run in order:

    controls  list control candidates for the authors to label (once, before export)
              in:  data/processed/candidate-pool.csv, the practice key
              out: data/raw/annotations/keys/detector_controls.csv  (fill `control_answer`; hidden)

    export    draw the sample, plant the controls and overlap, write the key and blind workbooks
              in:  the same, plus the filled detector_controls.csv
              out: data/raw/annotations/keys/detector_validation_key.csv  (hidden key, hashed)
                   batches/A{1,2[,3]}.xlsx                                 (blind workbooks)

Run:
    uv run python 02-corpus-construction/02-detector-validation/sample.py controls
    uv run python 02-corpus-construction/02-detector-validation/sample.py export [--annotators 3]
"""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook

from tagenpc.paths import ANNOTATIONS, PROCESSED
from tagenpc.workbook import add_guide_sheet, add_task_sheet

STAGE = Path(__file__).resolve().parent
GUIDELINES = STAGE.parent / "01-annotation-guidelines"
SEED = 42
KEYS = ANNOTATIONS / "keys"
KEY_PATH = KEYS / "detector_validation_key.csv"
CONTROLS_PATH = KEYS / "detector_controls.csv"
PRACTICE_KEY = KEYS / "practice_key.csv"

TOTAL = 1500              # sampled items, controls not included
N_ACCEPTED = 900          # the `taglish` stratum, for precision
CENSUS_BELOW = 50         # strata this small are taken whole (`undetermined`, 12 sentences)
# Prior Taglish rate per stratum, from an earlier audit of these reviews (SPEC → Method). Only the
# allocation uses them; the estimates come from the new gold.
PRIOR_RATE = {"pure_en": 0.01, "pure_tl": 0.55}

CONTROL_SHARE = 0.08      # controls as a share of the sample (≈ 120)
N_CONTROL_CANDIDATES = 240
OVERLAP_SHARE = 0.15      # share of non-control items every annotator labels

TAGLISH_LABELS = ["taglish", "pure_en", "pure_tl", "other_lang", "unclear"]
KEY_COLUMNS = {"sentence_id", "detector_label", "stratum", "is_control", "control_answer", "overlap", "annotators"}


def load_pool(path: Path) -> tuple[pd.DataFrame, set[str]]:
    """
    The candidate pool and the sentences the sample may not use: only the practice round's, whose
    labels are not independent (the same annotators label and discuss them in Phase 1).

    Sentences from earlier annotation rounds stay in on purpose, unlike in every other phase: the
    estimate must hold for the whole pool, so every sentence must be drawable, and those rounds were
    not random. Annotators re-judge them blind and the earlier labels are not used.
    """
    pool = pd.read_csv(path, keep_default_na=False)
    practice_ids = set(pd.read_csv(PRACTICE_KEY, keep_default_na=False)["sentence_id"])
    excluded = set(pool.loc[pool["sentence_id"].isin(practice_ids), "sentence"])
    return pool, excluded


def allocate(stratum_sizes: pd.Series) -> dict[str, int]:
    """
    Sample size per stratum.

    * ``taglish`` gets ``N_ACCEPTED`` (precision).
    * Strata under ``CENSUS_BELOW`` are taken whole.
    * The other rejected strata share the rest by Neyman allocation, n_h ∝ N_h · S_h, with
      S_h = sqrt(p_h (1 − p_h)) from ``PRIOR_RATE``. Most of the uncertainty in the false-negative
      count sits in ``pure_tl``, so it gets far more than its proportional share; the stratified
      estimator re-weights by pool size, so this adds no bias.
    """
    alloc = {"taglish": N_ACCEPTED}
    census = {s: int(n) for s, n in stratum_sizes.items() if s != "taglish" and n < CENSUS_BELOW}
    alloc.update(census)
    neyman = {s: stratum_sizes[s] * np.sqrt(p * (1 - p)) for s, p in PRIOR_RATE.items()}
    left = TOTAL - N_ACCEPTED - sum(census.values())
    weight = sum(neyman.values())
    for s, w in neyman.items():
        alloc[s] = int(round(left * w / weight))
    unknown = set(stratum_sizes.index) - set(alloc)
    assert not unknown, f"no allocation rule for strata {unknown}"
    return alloc


def draw_sample(pool: pd.DataFrame, excluded: set[str], alloc: dict[str, int]) -> pd.DataFrame:
    """Simple random sample within each stratum (seed 42), from sentences not excluded."""
    eligible = pool[~pool["sentence"].isin(excluded)]
    parts = []
    for stratum, n in alloc.items():
        rows = eligible[eligible["detector_label"] == stratum]
        n = min(n, len(rows))
        parts.append(rows.sample(n, random_state=SEED).assign(stratum=stratum))
    return pd.concat(parts, ignore_index=True)


def control_candidates(pool: pd.DataFrame, excluded: set[str]) -> pd.DataFrame:
    """
    Sentences likely to have an unambiguous answer, for the authors to confirm as controls.

    Drawn from outside every possible sample draw (the sample itself is excluded), a third each from:
    clear Taglish (several tokens of each language, high CMI), clear English (no Tagalog, no MIX,
    no UNK) and clear Tagalog (no English, no MIX, no UNK). The detector's label is only a hint:
    the author's ``control_answer`` is what counts.
    """
    sample_ids = set(draw_sample(pool, excluded, allocate(pool["detector_label"].value_counts()))["sentence_id"])
    p = pool[~pool["sentence"].isin(excluded) & ~pool["sentence_id"].isin(sample_ids)]
    words = p["sentence"].str.split().str.len()
    clear = {
        "taglish": p[(p["n_tl"] >= 3) & (p["n_en"] >= 3) & (p["mix_bin"] == "high") & (p["n_unk"] == 0)],
        "pure_en": p[(p["n_tl"] == 0) & (p["n_mix"] == 0) & (p["n_unk"] == 0) & (p["n_en"] >= 5) & (words <= 25)],
        "pure_tl": p[(p["n_en"] == 0) & (p["n_mix"] == 0) & (p["n_unk"] == 0) & (p["n_tl"] >= 5) & (words <= 25)],
    }
    per = N_CONTROL_CANDIDATES // len(clear)
    out = pd.concat([rows.sample(min(per, len(rows)), random_state=SEED) for rows in clear.values()])
    out = out.sample(frac=1, random_state=SEED)[["sentence_id", "sentence"]]
    return out.assign(control_answer="")


def load_controls(n_needed: int) -> pd.DataFrame:
    """
    The confirmed controls: rows of ``detector_controls.csv`` whose ``control_answer`` is a valid
    label. Blank rows are candidates the author rejected or did not reach. Stops if too few.
    """
    if not CONTROLS_PATH.exists():
        raise SystemExit(f"Run `sample.py controls` first, then fill control_answer in {CONTROLS_PATH}.")
    c = pd.read_csv(CONTROLS_PATH, keep_default_na=False)
    c["control_answer"] = c["control_answer"].str.strip().str.lower()
    bad = set(c["control_answer"]) - set(TAGLISH_LABELS) - {""}
    if bad:
        raise SystemExit(f"Unknown control_answer values in {CONTROLS_PATH.name}: {sorted(bad)}")
    confirmed = c[c["control_answer"] != ""]
    if len(confirmed) < n_needed:
        raise SystemExit(f"{len(confirmed)} confirmed controls in {CONTROLS_PATH.name}; export needs {n_needed}.")
    return confirmed.head(n_needed)


def assign_items(sample: pd.DataFrame, controls: pd.DataFrame, pool: pd.DataFrame, annotators: list[str]) -> pd.DataFrame:
    """
    The key: every item with its hidden fields and the annotators who get it.

    * ``OVERLAP_SHARE`` of the sampled items go to every annotator (agreement); the rest, and the
      controls, are split evenly (a control catch rate for each annotator).
    * Items are shuffled before ids are given, so an id says nothing about the stratum.
    """
    rng = np.random.default_rng(SEED)
    controls = controls.merge(pool[["sentence_id", "detector_label"]], on="sentence_id")
    items = pd.concat([
        sample.assign(is_control=False, control_answer=""),
        controls.assign(stratum="control", is_control=True),
    ], ignore_index=True)
    items = items.sample(frac=1, random_state=SEED).reset_index(drop=True)
    items.insert(0, "item_id", [f"d-{i + 1:04d}" for i in range(len(items))])

    n_overlap = int(round(OVERLAP_SHARE * (~items["is_control"]).sum()))
    overlap_idx = rng.choice(np.flatnonzero(~items["is_control"]), n_overlap, replace=False)
    items["overlap"] = False
    items.loc[overlap_idx, "overlap"] = True
    items["annotators"] = ";".join(annotators)
    for is_control in (False, True):  # split controls and the rest separately, so each is even
        single = items.index[~items["overlap"] & (items["is_control"] == is_control)]
        owners = np.resize(annotators, len(single))
        rng.shuffle(owners)
        items.loc[single, "annotators"] = owners
    return items


def write_workbook(items: pd.DataFrame, annotator: str, path: Path) -> None:
    """One blind workbook: instructions, the Taglish guide, the items and a time log."""
    wb = Workbook()
    info = wb.active
    info.title = "Instructions"
    for line in [
        f"Detector validation · annotator {annotator} · {len(items)} sentences",
        "",
        "Work alone. Do not discuss items with the other annotators until adjudication.",
        "1. Read the 'Guide - Taglish' sheet (the same rules as the practice round).",
        "2. Fill the 'Taglish' sheet: one label per row from the dropdown.",
        "3. Write the minutes you spent in the 'Time' sheet (add a row per session if you like).",
        "Put anything unsure or surprising in 'notes'.",
        "Labels: taglish, pure_en, pure_tl, other_lang (any Cebuano or other non-Tagalog Philippine-language word; removed), unclear.",
    ]:
        info.append([line])
    info.column_dimensions["A"].width = 110
    add_guide_sheet(wb, "Guide - Taglish", GUIDELINES / "taglish_definition.md")
    add_task_sheet(wb, "Taglish", items, {"label": TAGLISH_LABELS})
    time = wb.create_sheet("Time")
    time.append(["session", "minutes"])
    time.append([1, None])
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def controls(args: argparse.Namespace) -> None:
    """Write the control candidates for the authors to label; never overwrites a filled file."""
    if CONTROLS_PATH.exists() and (pd.read_csv(CONTROLS_PATH, keep_default_na=False)["control_answer"] != "").any():
        raise SystemExit(f"{CONTROLS_PATH} already has answers; delete it first to draw new candidates.")
    pool, excluded = load_pool(args.pool)
    cands = control_candidates(pool, excluded)
    CONTROLS_PATH.parent.mkdir(parents=True, exist_ok=True)
    cands.to_csv(CONTROLS_PATH, index=False)
    n = int(round(CONTROL_SHARE * TOTAL))
    print(f"Wrote {len(cands)} control candidates to {CONTROLS_PATH.relative_to(STAGE.parents[1])}.")
    print(f"Fill `control_answer` ({', '.join(TAGLISH_LABELS)}) for at least {n} you are certain of;")
    print("leave the rest blank. The labeller should not be one of the annotators.")


def export(args: argparse.Namespace) -> None:
    """Draw the sample, plant controls and overlap, write the key and the workbooks, check nothing leaks."""
    annotators = [f"A{i + 1}" for i in range(args.annotators)]
    pool, excluded = load_pool(args.pool)
    sizes = pool["detector_label"].value_counts()
    alloc = allocate(sizes)
    sample = draw_sample(pool, excluded, alloc)
    ctrl = load_controls(int(round(CONTROL_SHARE * TOTAL)))
    assert not set(ctrl["sentence_id"]) & set(sample["sentence_id"]), "a control is also a sampled item"
    items = assign_items(sample, ctrl, pool, annotators)
    assert items["sentence_id"].is_unique

    key = items[["item_id", "sentence_id", "detector_label", "stratum", "is_control", "control_answer",
                 "overlap", "annotators"]]
    KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
    key.to_csv(KEY_PATH, index=False)

    rng = np.random.default_rng(SEED + 1)
    for a in annotators:
        mine = items[items["annotators"].str.split(";").apply(lambda xs: a in xs)]
        mine = mine.iloc[rng.permutation(len(mine))]
        path = STAGE / "batches" / f"{a}.xlsx"
        write_workbook(mine[["item_id", "sentence"]], a, path)
        sheet = pd.read_excel(path, sheet_name="Taglish")
        leaked = KEY_COLUMNS & set(sheet.columns)
        assert not leaked, f"key column leaked into {path.name}: {leaked}"
        assert len(sheet) == len(mine)

    summary = items.groupby("stratum").agg(items=("item_id", "size"), overlap=("overlap", "sum"))
    summary["pool_size"] = sizes.reindex(summary.index)
    per_annotator = {a: int(items["annotators"].str.contains(a).sum()) for a in annotators}
    digest = hashlib.sha256(KEY_PATH.read_bytes()).hexdigest()[:12]
    print(f"Wrote {KEY_PATH.relative_to(STAGE.parents[1])} (sha256 {digest}…) and {len(annotators)} workbooks in batches/\n")
    print(summary.to_string(), "\n")
    print(f"{len(items)} items ({int(items['is_control'].sum())} controls, {int(items['overlap'].sum())} overlap); "
          f"per annotator: {per_annotator}; labels in total: {sum(per_annotator.values())}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pool", type=Path, default=PROCESSED / "candidate-pool.csv")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("controls", help="list control candidates for the authors to label")
    exp = sub.add_parser("export", help="draw the sample and write the key and blind workbooks")
    exp.add_argument("--annotators", type=int, default=2, choices=[2, 3])
    args = parser.parse_args()
    {"controls": controls, "export": export}[args.command](args)


if __name__ == "__main__":
    main()
