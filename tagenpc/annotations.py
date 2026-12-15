"""Sentences that earlier annotation rounds on this data already judged.

``data/raw/annotations/prior/`` holds two earlier annotation files on the same reviews: a
2,500-sentence translation-validation workbook (one sheet per annotator) and a 450-sentence
language-label audit. They are used only to keep those sentences out of new samples, so every
judgement in this corpus is made fresh.
"""

from pathlib import Path

import pandas as pd

from tagenpc.paths import ANNOTATIONS

PRIOR = ANNOTATIONS / "prior"
_ANNOTATOR_SHEETS = ["A1", "A2", "A3"]


def _read_validation_sheet(path: Path, sheet: str) -> pd.DataFrame:
    """Read one annotator sheet: skip the warning row, use row 1 as headers, keep each header's first line."""
    df = pd.read_excel(path, sheet_name=sheet, header=None)
    df.columns = [str(c).split("\n")[0].strip() for c in df.iloc[1]]
    return df.iloc[2:].reset_index(drop=True)


def previously_annotated_sentences(prior_dir: Path = PRIOR) -> set[str]:
    """
    Every sentence text in the earlier annotation files, for excluding them from new samples.

    Args:
        prior_dir: Folder with ``translation_validation.xlsx`` and ``detection_audit.csv``.

    Returns:
        The set of sentence strings, exactly as written in those files.
    """
    workbook = prior_dir / "translation_validation.xlsx"
    sentences: set[str] = set()
    for sheet in _ANNOTATOR_SHEETS:
        sentences |= set(_read_validation_sheet(workbook, sheet)["sentence"].dropna().astype(str))
    audit = pd.read_csv(prior_dir / "detection_audit.csv")
    sentences |= set(audit["sentence"].dropna().astype(str))
    return sentences
