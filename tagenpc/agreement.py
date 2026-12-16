"""Inter-annotator agreement for the corpus's annotation tasks.

Used by every phase with double-annotated items (practice round, detector validation, parallel set,
output evaluation). Each function takes one label list per annotator, aligned by item; items any
annotator left blank (``None`` / NaN / "") are dropped pairwise. Raw agreement is always reported
next to κ, because κ is misleading when one label dominates (the prevalence paradox).
"""

from itertools import combinations

import krippendorff
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score


def _present(*columns: list) -> np.ndarray:
    """Mask of items every given annotator labelled."""
    return np.logical_and.reduce([pd.notna(c) & (pd.Series(c).astype(str).str.strip() != "") for c in columns])


def pairwise_kappa(a: list, b: list, weights: str | None = None) -> dict[str, float]:
    """
    Cohen's κ and raw agreement for two annotators.

    Args:
        a, b: Labels per item, aligned.
        weights: None for nominal labels, "linear" for ordinal ones (e.g. a 1–5 rating such as severity).

    Returns:
        ``n`` (items both labelled), ``kappa`` and ``raw_agreement``.
    """
    a, b = pd.Series(a, dtype=object), pd.Series(b, dtype=object)
    keep = _present(a, b)
    a, b = a[keep].astype(str).str.strip(), b[keep].astype(str).str.strip()
    if len(a) == 0:
        return {"n": 0, "kappa": float("nan"), "raw_agreement": float("nan")}
    if weights:
        a, b = a.astype(float), b.astype(float)
    kappa = cohen_kappa_score(a, b, weights=weights) if len(set(a) | set(b)) > 1 else float("nan")
    return {"n": int(len(a)), "kappa": float(kappa), "raw_agreement": float((a.to_numpy() == b.to_numpy()).mean())}


def krippendorff_alpha(labels: list[list], level: str = "nominal") -> float:
    """
    Krippendorff's α over any number of annotators; blanks count as missing.

    Args:
        labels: One label list per annotator, aligned by item.
        level: "nominal" or "ordinal" (ordinal labels must be numeric).
    """
    table = pd.DataFrame(labels, dtype=object).T.replace("", np.nan)
    if level == "nominal":
        codes = {v: i for i, v in enumerate(sorted({str(x).strip() for x in table.stack()}))}
        data = table.apply(lambda col: col.map(lambda x: codes[str(x).strip()] if pd.notna(x) else np.nan))
    else:
        data = table.astype(float)
    data = data.to_numpy(dtype=float).T
    if np.isfinite(data).sum() == 0 or len(np.unique(data[np.isfinite(data)])) < 2:
        return float("nan")
    return float(krippendorff.alpha(reliability_data=data, level_of_measurement=level))


def agreement_table(labels: dict[str, list], task: str, weights: str | None = None, level: str = "nominal") -> pd.DataFrame:
    """
    One row per annotator pair (Cohen's κ, raw agreement) plus an ``all`` row with Krippendorff's α.

    Args:
        labels: Annotator id → labels, aligned by item.
        task: Task name written into the ``task`` column.
        weights: Passed to ``pairwise_kappa``.
        level: Passed to ``krippendorff_alpha``.
    """
    rows = []
    for x, y in combinations(sorted(labels), 2):
        rows.append({"task": task, "pair": f"{x}-{y}", **pairwise_kappa(labels[x], labels[y], weights)})
    rows.append({"task": task, "pair": "all", "n": int(_present(*labels.values()).sum()),
                 "kappa": float("nan"), "raw_agreement": float("nan"),
                 "alpha": krippendorff_alpha(list(labels.values()), level)})
    return pd.DataFrame(rows)
