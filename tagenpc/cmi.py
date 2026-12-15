"""Describe how a sentence mixes Tagalog and English, from its detector-v3 token labels.

* ``cmi``: the code-mixing index of Das & Gambäck (2014), 0–100.
* ``switch_points``: how many times the language changes.
* ``mix_bin``: low / mid / high, by fixed CMI cut points (20, 40).
* ``dominant_lang``: which language has more tokens.

MIX tokens (an English root with a Tagalog affix) count toward both languages, so for sentences
with MIX the CMI is only approximately 100 × the minority language's share.
"""

from tagenpc.detector import EN, MIX, TL

LEXICAL = (TL, EN, MIX)
MIX_BIN_CUTS = (20.0, 40.0)


def _n_tl_en(labels: list[str]) -> tuple[int, int]:
    """(n_tl, n_en) with every MIX token counted in both."""
    n_mix = labels.count(MIX)
    return labels.count(TL) + n_mix, labels.count(EN) + n_mix


def cmi(labels: list[str]) -> float:
    """
    Code-mixing index: ``100 × (1 − max(n_tl, n_en) / (n − u))``.

    Args:
        labels: v3 token labels of one sentence.

    Returns:
        0–100, rounded to 6 decimals, where ``n − u`` counts TL, EN and MIX tokens; 0 when there are
        none.
    """
    lexical = sum(lab in LEXICAL for lab in labels)
    if lexical == 0:
        return 0.0
    n_tl, n_en = _n_tl_en(labels)
    # Rounded so exact shares land on the bin edges (1 - 4/5 is 19.999... in floating point)
    return round(max(0.0, 100.0 * (1.0 - max(n_tl, n_en) / lexical)), 6)


def switch_points(labels: list[str]) -> int:
    """
    Number of language switches.

    Each MIX token is one switch (the switch is inside the word). Between consecutive TL / EN
    tokens, each change of language is one switch; NE, UNIV and UNK tokens are skipped over.
    """
    switches = labels.count(MIX)
    seq = [lab for lab in labels if lab in (TL, EN)]
    return switches + sum(a != b for a, b in zip(seq, seq[1:]))


def mix_bin(cmi_value: float) -> str:
    """``low`` (CMI < 20, insertional), ``mid`` (20 ≤ CMI < 40, dominant) or ``high`` (≥ 40, balanced)."""
    low_cut, high_cut = MIX_BIN_CUTS
    if cmi_value < low_cut:
        return "low"
    if cmi_value < high_cut:
        return "mid"
    return "high"


def dominant_lang(labels: list[str]) -> str:
    """``tl``, ``en`` or ``tie``, from MIX-inclusive TL and EN counts."""
    n_tl, n_en = _n_tl_en(labels)
    return "tl" if n_tl > n_en else "en" if n_en > n_tl else "tie"
