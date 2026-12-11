"""Per-token features for the word-level language identifier (v2).

The orthographic block is adapted from PinoyBot's ``features/ortographic.py``
(github.com/mbchavez27/pinoybot, MIT). The Tagalog-affix flag reuses the v1 affix regex so both
detectors share one definition of Tagalog morphology.
"""

import numpy as np

from tagenpc.lid_v1 import _TL_AFFIXES

VOWELS = set("aeiouAEIOU")
LETTER_PATTERNS = ["ng", "mga", "th", "sh", "ay", "ts", "ch", "w", "ny", "ck", "ph", "qu", "x", "z", "f", "v", "j", "c"]
FILIPINO_PREFIXES = ["mag", "nag", "pag", "ka", "pa", "ma", "pinaka", "naka", "maka", "ipa"]
FILIPINO_SUFFIXES = ["in", "an", "ang", "han", "hin", "ng"]
ENGLISH_SUFFIXES = ["ing", "tion", "ness", "ment", "ly", "ed", "ee", "er", "ist", "able", "ful", "ous"]


def orthographic_features(token: str) -> np.ndarray:
    """
    Orthographic and morphological features of one token.

    Args:
        token: A word token as it appears in the text (case preserved).

    Returns:
        1-D float array; the order matches ``ORTHOGRAPHIC_NAMES``.
    """
    lower = token.lower()
    length = len(token)
    feats = [
        min(length, 20) / 20,
        float(token.islower()),
        float(token.isupper()),
        float(token.istitle()),
        float("-" in token),
        sum(c in VOWELS for c in token) / max(length, 1),
        float(any(lower[i] == lower[i + 1] for i in range(length - 1))),
        # Reduplicated syllable at the start, common in Tagalog aspect marking (e.g. "gagamitin")
        float(length >= 4 and lower[:2] == lower[2:4]),
    ]
    feats += [float(p in lower) for p in LETTER_PATTERNS]
    feats += [
        float(any(lower.startswith(p) for p in FILIPINO_PREFIXES)),
        float(any(lower.endswith(s) for s in FILIPINO_SUFFIXES)),
        float(any(lower.endswith(s) for s in ENGLISH_SUFFIXES)),
        float(length >= 5 and bool(_TL_AFFIXES.match(lower))),
    ]
    return np.array(feats, dtype=float)


ORTHOGRAPHIC_NAMES = (
    ["len", "is_lower", "is_upper", "is_title", "has_hyphen", "vowel_ratio", "double_letter", "redup_cv"]
    + [f"has_{p}" for p in LETTER_PATTERNS]
    + ["fil_prefix", "fil_suffix", "eng_suffix", "tl_affix_regex"]
)


def orthographic_matrix(tokens: list[str] | np.ndarray) -> np.ndarray:
    """
    Stack ``orthographic_features`` for many tokens (used inside the sklearn pipeline).

    Args:
        tokens: Sequence of token strings.

    Returns:
        2-D array of shape (n_tokens, n_features).
    """
    return np.vstack([orthographic_features(str(t)) for t in tokens])
