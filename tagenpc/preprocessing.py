"""Review cleaning and sentence segmentation shared by every pipeline stage.

Moved verbatim from v1's ``notebooks/01-preprocessing/01-preprocessing.ipynb`` (tag ``ailric-2026``).
Applied to ``data/raw/shopee_reviews.xlsx``, ``clean_reviews`` -> ``split_sentences`` ->
``filter_sentences`` reproduces v1's 62,366-sentence pool exactly, in the same order.
"""

import html
import re
import unicodedata

import nltk
import pandas as pd
from nltk.tokenize import sent_tokenize

MIN_WORDS, MAX_WORDS = 5, 25

# Shopee review template field labels, stripped so only the buyer's own text remains
TEMPLATE_FIELDS = [
    "Suitable Occasion", "Suitability", "Material Quality", "Material",
    "Appearance & Design", "Appearance", "Colour", "Color", "Performance",
    "Styling", "Suggested Look", "Wearing Comfort", "Value for Money",
    "Functionality", "Quality", "Packaging",
]
_field_pattern = "|".join(re.escape(f) for f in TEMPLATE_FIELDS)
_template_line_re = re.compile(
    r"(?:[A-Za-z &]*?)?(?:" + _field_pattern + r")\s*:[^\n]*",
    flags=re.IGNORECASE,
)

# Emoji, pictograph, dingbat, enclosed-character and flag ranges
_EMOJI_RE = re.compile(
    "["
    "\U0001F600-\U0001F64F"
    "\U0001F300-\U0001F5FF"
    "\U0001F680-\U0001F6FF"
    "\U0001F700-\U0001F77F"
    "\U0001F780-\U0001F7FF"
    "\U0001F800-\U0001F8FF"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FA6F"
    "\U0001FA70-\U0001FAFF"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "\U0001F1E0-\U0001F1FF"
    "]+",
    flags=re.UNICODE,
)


def clean_text(text: object) -> str:
    """Normalize one review and strip template fields and noise; non-strings become ""."""
    if pd.isna(text) or not isinstance(text, str):
        return ""
    text = text.encode("utf-8", "ignore").decode("utf-8", "ignore")
    text = unicodedata.normalize("NFKC", text)
    text = html.unescape(text)
    text = text.replace("‘", "'").replace("’", "'")
    text = text.replace("“", '"').replace("”", '"')
    text = _template_line_re.sub("", text)
    text = re.sub(r"\r\n|\r|\n", " ", text)
    text = re.sub(r"http\S+|www\.\S+", "", text)
    text = re.sub(r"\S+@\S+", "", text)
    text = re.sub(r"@\w+", "", text)
    text = re.sub(r"\b(\w)\s+ve\b", r"\1've", text)
    text = re.sub(r"\bI\s+m\b", "I'm", text)
    text = re.sub(r"\b(\w)\s+t\b", r"\1't", text)
    text = _EMOJI_RE.sub("", text)
    text = re.sub(r":\)|:\(|:D|:'\)", "", text)
    text = re.sub(r"[\x00-\x1F\x7F]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def clean_reviews(texts: pd.Series) -> pd.Series:
    """
    Clean every review, then drop near-empty (<= 2 chars), oversized (>= 1,000 chars) and duplicate ones.

    Args:
        texts: Raw review texts.

    Returns:
        Cleaned, deduplicated texts with a fresh 0..n-1 index (the review id).
    """
    cleaned = texts.apply(clean_text)
    cleaned = cleaned[(cleaned.str.len() > 2) & (cleaned.str.len() < 1000)]
    return cleaned.drop_duplicates().reset_index(drop=True)


def split_sentences(reviews: pd.Series) -> pd.DataFrame:
    """
    Split each review into sentences with NLTK punkt, one row per sentence.

    Args:
        reviews: Cleaned review texts, indexed by review id.

    Returns:
        DataFrame with ``source_review_id`` and ``sentence``; empty sentences are dropped.
    """
    nltk.download("punkt", quiet=True)
    nltk.download("punkt_tab", quiet=True)
    sentences = reviews.apply(lambda x: sent_tokenize(x) if isinstance(x, str) else []).explode()
    df = sentences.rename("sentence").rename_axis("source_review_id").reset_index()
    df = df.dropna(subset=["sentence"])
    return df[df["sentence"].str.strip().astype(bool)]


def filter_sentences(df: pd.DataFrame, min_words: int = MIN_WORDS, max_words: int = MAX_WORDS) -> pd.DataFrame:
    """
    Keep sentences of ``min_words``-``max_words`` whitespace tokens and drop exact duplicates.

    Args:
        df: Output of ``split_sentences``.
        min_words: Shortest sentence kept.
        max_words: Longest sentence kept.

    Returns:
        The filtered rows (first occurrence wins), reindexed 0..n-1.
    """
    return drop_exact_duplicates(filter_length(df, min_words, max_words))


def filter_length(df: pd.DataFrame, min_words: int = MIN_WORDS, max_words: int = MAX_WORDS) -> pd.DataFrame:
    """Keep sentences of ``min_words``-``max_words`` whitespace tokens (index kept)."""
    n_words = df["sentence"].str.split().str.len()
    return df[(n_words >= min_words) & (n_words <= max_words)]


def drop_exact_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """Drop repeated sentences (first occurrence wins) and reindex 0..n-1."""
    return df.drop_duplicates(subset=["sentence"]).reset_index(drop=True)


# ── v3 additions (candidate pool) ─────────────────────────────────────────────────────────────────
# Shopee template labels v1 misses. They appear only at the start of a line ("Design: Excellent\n"),
# so they are matched there and nowhere else: "mamili ng design:/" inside a sentence is untouched.
EXTRA_TEMPLATE_FIELDS = ["Design", "Pack"]
_extra_template_re = re.compile(
    r"(?m)^[ \t]*(?:" + "|".join(EXTRA_TEMPLATE_FIELDS) + r")[ \t]*:[^\n]*",
    flags=re.IGNORECASE,
)


def clean_text_v3(text: object) -> str:
    """v1's ``clean_text`` after removing the line-initial template labels it misses (Design:, Pack:)."""
    if isinstance(text, str):
        text = _extra_template_re.sub("", text)
    return clean_text(text)


def clean_reviews_v3(texts: pd.Series) -> pd.Series:
    """``clean_reviews`` with ``clean_text_v3``: same length filters and exact dedup."""
    cleaned = texts.apply(clean_text_v3)
    cleaned = cleaned[(cleaned.str.len() > 2) & (cleaned.str.len() < 1000)]
    return cleaned.drop_duplicates().reset_index(drop=True)


def near_duplicate_key(sentence: str) -> str:
    """Lowercase, letters and spaces only, single-spaced: sentences sharing a key are near-duplicates."""
    letters = re.sub(r"[^a-z ]", "", sentence.lower())
    return re.sub(r" +", " ", letters).strip()


_PRICE_RE = re.compile(r"(?:₱|php|p)\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:php|pesos?)\b")
_NUM_RE = re.compile(r"\b\d[\d,.:/]*[a-z]*\b")
_URL_RE = re.compile(r"https?://\S+|www\.\S+")


def lid_text(sentence: str) -> str:
    """
    The copy language ID reads: lowercased, with URLs, prices (₱199, 199php) and numbers with their
    unit (3pcs, 2x, 10:30) replaced by the mask token ``<m>``. The original sentence is kept for
    translation; only this copy is masked.
    """
    text = sentence.lower()
    text = _URL_RE.sub(" <m> ", text)
    text = _PRICE_RE.sub(" <m> ", text)
    text = _NUM_RE.sub(" <m> ", text)
    return re.sub(r"\s+", " ", text).strip()
