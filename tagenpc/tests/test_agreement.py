"""Agreement helpers: hand-checkable cases."""

import math

from tagenpc.agreement import agreement_table, krippendorff_alpha, pairwise_kappa


def test_perfect_agreement():
    r = pairwise_kappa(["taglish", "pure_en", "taglish"], ["taglish", "pure_en", "taglish"])
    assert r == {"n": 3, "kappa": 1.0, "raw_agreement": 1.0}


def test_blanks_are_dropped_pairwise():
    r = pairwise_kappa(["taglish", "", "pure_en", None], ["taglish", "pure_tl", "pure_en", "pure_en"])
    assert r["n"] == 2


def test_prevalence_paradox_shows_in_raw_agreement():
    a = ["taglish"] * 19 + ["pure_en"]
    b = ["taglish"] * 20
    r = pairwise_kappa(a, b)
    assert r["raw_agreement"] == 0.95 and r["kappa"] == 0.0


def test_weighted_kappa_on_ordinal_scale():
    near = pairwise_kappa([1, 2, 3, 4, 5], [1, 2, 3, 5, 5], weights="linear")["kappa"]
    far = pairwise_kappa([1, 2, 3, 4, 5], [1, 2, 3, 1, 5], weights="linear")["kappa"]
    assert near > far


def test_alpha_and_table():
    assert krippendorff_alpha([["a", "b", "a"], ["a", "b", "a"]]) == 1.0
    t = agreement_table({"A1": ["a", "b"], "A2": ["a", "b"], "A3": ["a", "a"]}, "taglish")
    assert list(t["pair"]) == ["A1-A2", "A1-A3", "A2-A3", "all"]
    assert not math.isnan(t.loc[t["pair"] == "all", "alpha"].iloc[0])
