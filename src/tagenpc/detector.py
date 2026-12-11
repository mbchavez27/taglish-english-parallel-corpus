"""Rule-based three-tier Taglish detector: lexicon -> Tagalog affixes -> langid.

* **v1** selected the 2,184 released pairs. Its lexicons and ``token_level_split`` were moved
  verbatim from ``notebooks/01-preprocessing/01-preprocessing.ipynb``. Do not edit them: any change
  alters ``data/processed/taglish-sentences.csv``, which ``make verify`` checks.
* **v2** is v1 with five e-commerce loanwords moved from the Tagalog to the English lexicon. The
  detection-audit codebook counts them as English, and v1 counted them as Tagalog. This was the
  largest source of v1 false positives ("Thank you seller"). v2 selects sentences for new
  annotation batches.
"""

import re

import langid

TAGALOG_LEXICON = {
    # Particles & function words
    "ng", "sa", "na", "at", "ay", "pa", "din", "rin", "lang", "po", "ho",
    "opo", "daw", "raw", "man", "nga", "naman", "pala", "kaya", "kasi",
    "pero", "kahit", "kung", "para", "dahil", "habang", "kapag", "tapos",
    "pag", "nung", "nun", "nang", "yung", "ung", "yun", "ko", "mo",
    # Pronouns
    "ako", "ikaw", "siya", "kami", "kayo", "sila", "niya", "nila",
    "namin", "atin", "akin", "iyo", "natin", "kanila", "kaniya", "tayo",
    "ito", "iyan", "iyon", "dito", "diyan", "doon", "sya", "nya",
    # Determiners
    "ang", "mga", "isa", "isang",
    # Adjectives
    "maganda", "ganda", "mabait", "masaya", "malaki", "maliit", "bago",
    "matibay", "malambot", "matagal", "totoo", "tama", "mura", "mahal",
    "maayos", "magaan", "komportable", "gandang", "magaling", "mabilis",
    "makulit", "magara", "mainit", "malamig", "maliwanag",
    # Verbs
    "dumating", "sinukat", "nagustuhan", "gustong", "gusto", "ayaw",
    "sinuot", "binili", "bumili", "bili", "isuot", "gamitin",
    "natanggap", "subok", "sukat", "lakad", "hatid", "bilhin", "ipahubad",
    # Nouns
    "sapatos", "damit", "bata", "anak", "paa", "kuya", "ate",
    "nanay", "tatay", "kapatid", "lolo", "lola", "kaibigan",
    # Adverbs / expressions
    "sobra", "grabe", "talaga", "lagi", "ulit", "muli", "sana", "lahat",
    "maraming", "salamat", "sulit", "legit", "syempre", "sigurado",
    "hindi", "wala", "meron", "mayroon", "oo", "sige", "agad",
    # English loanwords used inside fully Tagalog sentences (not a code-switch signal)
    "baby", "order", "seller", "rider", "shopee",
    # Spanish loanwords fully integrated into Filipino
    "presyo", "piso", "barya", "libre", "gratis", "luto", "mesa",
    "silla", "kwarto", "banyo", "sala", "diyos", "santo", "santa",
}

ENGLISH_LEXICON = {
    "good", "nice", "great", "love", "very", "best", "fast", "true",
    "quality", "thank", "thanks", "you", "the", "and", "for", "with",
    "this", "that", "are", "was", "buy", "got", "get", "fit", "big",
    "small", "cute", "excellent", "perfect", "satisfied", "recommend",
    "shipping", "delivery", "received", "ordered", "arrived", "packed",
    "worth", "cheap", "expensive", "new", "well", "more", "also", "not",
    "but", "just", "even", "still", "already", "really", "all", "what",
    "see", "so", "it", "is", "my", "our", "its", "has", "have", "will",
    "can", "wow", "super",
    # E-commerce domain words that langid misclassifies as Tagalog
    "shoes", "shirt", "pants", "dress", "bag", "box", "packaging",
    "size", "color", "design",
}

# Tagalog affixes for inflected forms missing from the lexicon (e.g. nagpadala, makapaniwala)
_TL_AFFIXES = re.compile(
    r"^(nag|naka|na|ma|mag|maka|pag|pa|ipa|ipag|ipang|"
    r"pinag|pinaka|makapag|nakapag|napag|mapag|mapang|"
    r"pang|sang|tag|taga|makipag|nakipag|um|in|ka|ika).+"
    r"|.+(an|han|hin|ngan|anan|inan)$",
    re.IGNORECASE,
)

# Deterministic detection; langid is restricted to the two languages of interest
langid.set_languages(["tl", "en"])


def token_level_split(sentence: str) -> tuple[float, float]:
    """Return (tl_ratio, en_ratio) over the tokens the three-tier detector could label."""
    tokens = [t for t in re.findall(r"\b[a-zA-Z]+\b", sentence) if len(t) >= 2]
    tl_count, en_count = 0, 0
    for token in tokens:
        t_lower = token.lower()
        if t_lower in TAGALOG_LEXICON:
            tl_count += 1
        elif t_lower in ENGLISH_LEXICON:
            en_count += 1
        elif len(token) >= 5 and _TL_AFFIXES.match(t_lower):
            tl_count += 1
        elif len(token) >= 4:
            lang, conf = langid.classify(token)
            if lang == "tl":
                tl_count += 1
            elif lang == "en" and conf > -2.0:
                en_count += 1
    total = tl_count + en_count
    if total == 0:
        return 0.0, 0.0
    return tl_count / total, en_count / total


def predicted_label(tl: float, en: float) -> str:
    """Map token ratios to the detector's sentence label."""
    if tl > 0 and en > 0:
        return "taglish"
    if tl > 0:
        return "pure_tl"
    if en > 0:
        return "pure_en"
    return "undetermined"


TOKEN_RE = re.compile(r"\b[a-zA-Z]+\b")


def tag_tokens_v1(
    sentence: str,
    use_lexicon: bool = True,
    use_affixes: bool = True,
    use_langid: bool = True,
    min_langid_len: int = 4,
    tagalog_lexicon: frozenset[str] | set[str] | None = None,
    english_lexicon: frozenset[str] | set[str] | None = None,
) -> list[tuple[str, str | None]]:
    """
    Tag each token with the v1 tiers; switches allow tier ablation.

    Args:
        sentence: Raw sentence text.
        use_lexicon: Apply the Tier 1 lexicon lookup.
        use_affixes: Apply the Tier 2 Tagalog affix regex.
        use_langid: Apply the Tier 3 langid fallback.
        min_langid_len: Shortest token sent to langid (v1 skips 2-3 character tokens).
        tagalog_lexicon: Override for TAGALOG_LEXICON.
        english_lexicon: Override for ENGLISH_LEXICON.

    Returns:
        (token, label) pairs; label is "tl", "en" or None when no tier fires.
    """
    tl_lex = TAGALOG_LEXICON if tagalog_lexicon is None else tagalog_lexicon
    en_lex = ENGLISH_LEXICON if english_lexicon is None else english_lexicon
    tagged = []
    for token in [t for t in TOKEN_RE.findall(sentence) if len(t) >= 2]:
        t_lower = token.lower()
        label = None
        if use_lexicon and t_lower in tl_lex:
            label = "tl"
        elif use_lexicon and t_lower in en_lex:
            label = "en"
        elif use_affixes and len(token) >= 5 and _TL_AFFIXES.match(t_lower):
            label = "tl"
        elif use_langid and len(token) >= min_langid_len:
            lang, conf = langid.classify(token)
            if lang == "tl":
                label = "tl"
            elif lang == "en" and conf > -2.0:
                label = "en"
        tagged.append((token, label))
    return tagged


def sentence_label_from_tags(labels: list[str | None]) -> str:
    """
    Map per-token labels to the sentence label used throughout the pipeline.

    Args:
        labels: Token labels from ``tag_tokens_v1`` ("tl", "en" or None).

    Returns:
        "taglish", "pure_tl", "pure_en" or "undetermined".
    """
    return predicted_label(float("tl" in labels), float("en" in labels))


# v2: English loanwords that v1 listed as Tagalog (see module docstring)
LOANWORDS = frozenset({"baby", "order", "seller", "rider", "shopee"})
TAGALOG_LEXICON_V2 = frozenset(TAGALOG_LEXICON - LOANWORDS)
ENGLISH_LEXICON_V2 = frozenset(ENGLISH_LEXICON | LOANWORDS)


def detect_v2(sentence: str) -> str:
    """
    Sentence label from the v2 detector (v1 tiers with the loanword fix).

    Args:
        sentence: Raw sentence text.

    Returns:
        "taglish", "pure_tl", "pure_en" or "undetermined".
    """
    tags = tag_tokens_v1(sentence, tagalog_lexicon=TAGALOG_LEXICON_V2, english_lexicon=ENGLISH_LEXICON_V2)
    return sentence_label_from_tags([lab for _, lab in tags])
