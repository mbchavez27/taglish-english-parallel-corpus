"""Population estimates of a detector's Taglish precision, recall and F1 from stratified gold.

The human gold was sampled within strata of the v1 detector's label (see ``tagenpc.gold``), at
very different rates per stratum. Each stratum's sample rates of TP / FP / FN are therefore scaled
by that stratum's size in the 62,366-sentence pool before precision and recall are computed. The
same estimator scores v1, v2 and every ablation, so their numbers are directly comparable.
"""

import numpy as np
import pandas as pd


def _counts(pred: np.ndarray, gold: np.ndarray, strata: np.ndarray, sizes: pd.Series) -> np.ndarray:
    """Population-scaled (TP, FP, FN) summed over strata."""
    total = np.zeros(3)
    for s, n_pop in sizes.items():
        m = strata == s
        if not m.any():
            continue
        p, g = pred[m], gold[m]
        total += n_pop * np.array([(p & g).mean(), (p & ~g).mean(), (~p & g).mean()])
    return total


def _prf(tp: float, fp: float, fn: float) -> tuple[float, float, float]:
    """Precision, recall and F1 from (possibly fractional) counts."""
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def stratified_prf(
    pred_taglish: np.ndarray,
    gold_taglish: np.ndarray,
    strata: np.ndarray,
    stratum_sizes: pd.Series,
    n_boot: int = 10_000,
    seed: int = 42,
) -> dict[str, float]:
    """
    Stratum-weighted Taglish precision / recall / F1 with a stratified bootstrap CI.

    Args:
        pred_taglish: Detector says Taglish, one bool per gold row.
        gold_taglish: Human gold Taglish, one bool per gold row.
        strata: v1 stratum each gold row was sampled from.
        stratum_sizes: Pool size of each stratum (index = stratum name).
        n_boot: Bootstrap resamples (rows resampled within each stratum).
        seed: RNG seed for the bootstrap.

    Returns:
        Dict with precision / recall / f1, est_tp / est_fp / est_fn, and *_ci_low / *_ci_high.
    """
    pred = np.asarray(pred_taglish, dtype=bool)
    gold = np.asarray(gold_taglish, dtype=bool)
    strata = np.asarray(strata)
    tp, fp, fn = _counts(pred, gold, strata, stratum_sizes)
    precision, recall, f1 = _prf(tp, fp, fn)

    rng = np.random.default_rng(seed)
    idx = {s: np.flatnonzero(strata == s) for s in stratum_sizes.index if (strata == s).any()}
    boot = np.empty((n_boot, 4))
    for b in range(n_boot):
        take = np.concatenate([rng.choice(i, i.size) for i in idx.values()])
        c = _counts(pred[take], gold[take], strata[take], stratum_sizes)
        boot[b] = (c[2], *_prf(*c))
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)

    return {
        "precision": precision, "precision_ci_low": lo[1], "precision_ci_high": hi[1],
        "recall": recall, "recall_ci_low": lo[2], "recall_ci_high": hi[2],
        "f1": f1, "f1_ci_low": lo[3], "f1_ci_high": hi[3],
        "est_tp": tp, "est_fp": fp, "est_fn": fn, "est_fn_ci_low": lo[0], "est_fn_ci_high": hi[0],
    }


def paired_difference(
    pred_a: np.ndarray,
    pred_b: np.ndarray,
    gold_taglish: np.ndarray,
    strata: np.ndarray,
    stratum_sizes: pd.Series,
    n_boot: int = 10_000,
    seed: int = 42,
) -> dict[str, float]:
    """
    Difference B − A in stratum-weighted precision / recall / F1, with a paired bootstrap.

    Both detectors are scored on the same resampled rows in every replicate, so the interval
    reflects the difference itself rather than two independent intervals.

    Args:
        pred_a: Detector A says Taglish, one bool per gold row.
        pred_b: Detector B says Taglish, one bool per gold row.
        gold_taglish: Human gold Taglish, one bool per gold row.
        strata: v1 stratum each gold row was sampled from.
        stratum_sizes: Pool size of each stratum.
        n_boot: Bootstrap resamples.
        seed: RNG seed.

    Returns:
        Dict with delta_precision / delta_recall / delta_f1 and their *_ci_low / *_ci_high.
    """
    a, b = np.asarray(pred_a, dtype=bool), np.asarray(pred_b, dtype=bool)
    gold, strata = np.asarray(gold_taglish, dtype=bool), np.asarray(strata)

    def delta(take: np.ndarray) -> np.ndarray:
        pa = _prf(*_counts(a[take], gold[take], strata[take], stratum_sizes))
        pb = _prf(*_counts(b[take], gold[take], strata[take], stratum_sizes))
        return np.array(pb) - np.array(pa)

    point = delta(np.arange(gold.size))
    rng = np.random.default_rng(seed)
    idx = [np.flatnonzero(strata == s) for s in stratum_sizes.index if (strata == s).any()]
    boot = np.array([delta(np.concatenate([rng.choice(i, i.size) for i in idx])) for _ in range(n_boot)])
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    out = {}
    for k, name in enumerate(["precision", "recall", "f1"]):
        out[f"delta_{name}"] = point[k]
        out[f"delta_{name}_ci_low"] = lo[k]
        out[f"delta_{name}_ci_high"] = hi[k]
    return out
