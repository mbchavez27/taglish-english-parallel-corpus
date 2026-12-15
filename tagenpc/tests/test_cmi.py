"""Hand examples for the code-mixing description (stage 01-preprocessing acceptance)."""

import pytest

from tagenpc.cmi import cmi, dominant_lang, mix_bin, switch_points


def test_all_tagalog_is_zero():
    assert cmi(["TL", "TL", "TL"]) == 0


def test_one_switch_in_four_tokens_is_25():
    assert cmi(["TL", "TL", "TL", "EN"]) == 25


def test_even_split_is_50():
    assert cmi(["TL", "EN", "TL", "EN"]) == 50


def test_one_english_in_five_is_20_and_mid():
    value = cmi(["TL", "TL", "TL", "TL", "EN"])
    assert value == pytest.approx(20)
    assert mix_bin(value) == "mid"


def test_non_lexical_tokens_are_ignored():
    assert cmi(["TL", "NE", "UNIV", "UNK", "EN"]) == 50
    assert cmi(["NE", "UNIV"]) == 0


@pytest.mark.parametrize(("value", "expected"), [(0, "low"), (19.9, "low"), (20, "mid"), (39.9, "mid"), (40, "high"), (50, "high")])
def test_mix_bin_edges(value, expected):
    assert mix_bin(value) == expected


def test_switch_points():
    assert switch_points(["TL", "TL", "EN", "TL"]) == 2
    assert switch_points(["TL", "NE", "EN"]) == 1
    assert switch_points(["MIX", "TL"]) == 1


def test_dominant_lang():
    assert dominant_lang(["TL", "TL", "EN"]) == "tl"
    assert dominant_lang(["TL", "EN"]) == "tie"
    assert dominant_lang(["EN", "EN", "MIX"]) == "en"
