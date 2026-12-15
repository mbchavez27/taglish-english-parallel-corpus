"""Cleaning additions used by the candidate pool."""

from tagenpc.preprocessing import clean_text_v3, lid_text, near_duplicate_key


def test_line_initial_design_and_pack_labels_are_removed():
    raw = "Quality:excellent\nDesign: Excellent\nPack:excellent\n\nVery good, excellent material."
    assert clean_text_v3(raw) == "Very good, excellent material."


def test_design_inside_a_sentence_is_kept():
    raw = "Ala na kasing choices na pwede mamili ng design:/"
    assert "design" in clean_text_v3(raw)


def test_near_duplicate_key_ignores_case_punctuation_and_digits():
    assert near_duplicate_key("Ganda!! Salamat po 2") == near_duplicate_key("ganda salamat po")


def test_lid_text_masks_numbers_and_prices():
    assert lid_text("3pcs for ₱199 at 10:30") == "<m> for <m> at <m>"
