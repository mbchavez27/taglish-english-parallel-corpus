"""Load the human sentence-level Taglish judgements used to evaluate detectors.

Two samples exist, both drawn from strata defined by the v1 detector's label:

* **Batch** (v1 = taglish): the 2,500-pair translation-validation batch. A sentence is gold
  not-Taglish when any annotator set ``not_taglish``. Not a random sample of its stratum: it is the
  first 2,500 usable sentences in preprocessing order.
* **Audit** (v1 = pure_en / pure_tl / undetermined): the 450-sentence false-negative audit,
  majority vote of three annotators; ties and ``unclear`` count as not Taglish.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ANNOTATORS = ["A1", "A2", "A3"]


def _read_validation_sheet(path: Path, sheet: str) -> pd.DataFrame:
    """Read one annotator sheet: skip the warning row, use row 1 as headers, keep each header's first line."""
    df = pd.read_excel(path, sheet_name=sheet, header=None)
    df.columns = [str(c).split("\n")[0].strip() for c in df.iloc[1]]
    return df.iloc[2:].reset_index(drop=True)


def load_batch_gold(root: Path) -> pd.DataFrame:
    """
    Gold Taglish flags for the 2,500-sentence translation-validation batch.

    Args:
        root: Repository root.

    Returns:
        DataFrame with ``sentence``, ``v1_label`` ("taglish") and boolean ``gold_taglish``.
    """
    path = root / "data" / "raw" / "annotations" / "v1" / "translation_validation.xlsx"
    sheets = [_read_validation_sheet(path, a) for a in ANNOTATORS]
    flagged = np.logical_or.reduce([(s["not_taglish"] == True).to_numpy() for s in sheets])  # noqa: E712
    return pd.DataFrame({
        "sample": "batch",
        "sentence": sheets[0]["sentence"].astype(str).to_numpy(),
        "v1_label": "taglish",
        "gold_label": np.where(flagged, "not_taglish", "taglish"),
        "gold_taglish": ~flagged,
    })


def _majority(votes: list) -> str | None:
    """Strict-majority label among non-missing votes; None when tied."""
    votes = [v for v in votes if pd.notna(v)]
    if not votes:
        return None
    counts = pd.Series(votes).value_counts()
    return counts.index[0] if counts.iloc[0] > len(votes) / 2 else None


def load_audit_gold(root: Path) -> pd.DataFrame:
    """
    Gold labels for the 450-sentence audit of v1-excluded sentences.

    Args:
        root: Repository root.

    Returns:
        DataFrame with ``annot_id``, ``sentence``, ``v1_label`` (audit stratum), ``gold_label``
        (taglish / pure_en / pure_tl / unclear / None for ties) and boolean ``gold_taglish``.
    """
    ann_dir = root / "data" / "raw" / "annotations" / "v1"
    ann = pd.read_csv(ann_dir / "detection_audit.csv")
    key = pd.read_csv(ann_dir / "detection_audit_key.csv")
    df = ann.merge(key[["annot_id", "predicted_label"]], on="annot_id", how="inner")
    gold = [_majority([r.ann1, r.ann2, r.ann3]) for r in df.itertuples()]
    return pd.DataFrame({
        "sample": "audit",
        "annot_id": df["annot_id"].to_numpy(),
        "sentence": df["sentence"].astype(str).to_numpy(),
        "v1_label": df["predicted_label"].to_numpy(),
        "gold_label": gold,
        "gold_taglish": np.array([g == "taglish" for g in gold]),
    })


def load_detection_gold(root: Path) -> pd.DataFrame:
    """
    Batch and audit gold stacked, with the v1 stratum each row was sampled from.

    Args:
        root: Repository root.

    Returns:
        Concatenation of ``load_batch_gold`` and ``load_audit_gold``.
    """
    return pd.concat([load_batch_gold(root), load_audit_gold(root)], ignore_index=True)
