"""Hand examples for the detector: at least one per label (stage 01-preprocessing acceptance)."""

import pytest

from tagenpc.detector import detect, label_counts, tag_tokens
from tagenpc.preprocessing import lid_text


def labels(sentence: str) -> dict[str, str]:
    return dict(tag_tokens(lid_text(sentence)))


def test_mix_token_and_taglish_sentence():
    assert labels("Nag-order ako ng shoes")["nag-order"] == "MIX"
    assert detect(lid_text("Nag-order ako ng shoes")) == "taglish"


def test_insertional_switch_is_taglish_at_k1():
    assert detect(lid_text("Ang ganda ng quality"), k=1) == "taglish"
    assert detect(lid_text("Ang ganda ng quality"), k=2) == "pure_tl"


def test_brand_is_ne():
    assert labels("Thank you J&T rider")["j&t"] == "NE"
    assert labels("Nagbayad ako sa gcash")["gcash"] == "NE"


def test_numbers_and_prices_are_univ():
    tags = tag_tokens(lid_text("3pcs ₱199"))
    assert [lab for _, lab in tags] == ["UNIV", "UNIV"]


def test_label_set_is_tagalog_english_only():
    assert set(label_counts(tag_tokens("nindot kaayo ug lami"))) == {"TL", "EN", "MIX", "NE", "UNIV", "UNK"}


@pytest.mark.parametrize("word", ["mahal", "pagod", "maganda", "pangit", "magaling"])
def test_tagalog_words_that_look_affixed_are_not_mix(word):
    assert labels(f"{word} talaga")[word] != "MIX"


@pytest.mark.parametrize("token", ["nagdeliver", "natry", "nag-oorder", "nagsesend", "i-ship", "pinaorder"])
def test_mix_forms(token):
    assert labels(f"{token} na")[token] == "MIX"


@pytest.mark.parametrize("token", ["ilove", "mag-aral", "pre-order"])
def test_not_mix(token):
    assert labels(f"{token} na")[token] != "MIX"


def test_shopee_stays_english_loanword():
    assert labels("Salamat shopee")["shopee"] == "EN"


def test_unlabelled_short_words_are_unk():
    assert labels("di ko alam")["di"] == "UNK"


def test_ablation_switches_turn_tiers_off():
    assert dict(tag_tokens("napakaganda"))["napakaganda"] == "TL"          # affix tier
    assert dict(tag_tokens("napakaganda", use_affixes=False, use_langid=False))["napakaganda"] == "UNK"
    assert dict(tag_tokens("seller", use_lexicon=False, use_langid=False))["seller"] == "UNK"
