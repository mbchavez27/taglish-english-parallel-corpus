"""Rule-based three-tier Taglish detector: lexicon -> Tagalog affixes -> langid.

* **v1** selected the 2,184 released pairs (tag ``ailric-2026``). Its lexicons were moved verbatim from
  v1's preprocessing notebook. Do not edit them: ``tag_tokens_v1`` with default arguments must keep
  reproducing v1's labels, which the ablations and v3 build on.
* **v2** is v1 with five e-commerce loanwords moved from the Tagalog to the English lexicon. The
  detection-audit codebook counts them as English, and v1 counted them as Tagalog. This was the
  largest source of v1 false positives ("Thank you seller"). It is kept as history and as an
  ablation point; v3 builds on it.
* **v3** (``tag_tokens_v3``, ``detect_v3``) labels every token TL, EN, MIX, NE, OTH or UNIV and
  selects the candidate pool (stage ``01-preprocessing/01-candidate-pool``).
"""

import re
from functools import lru_cache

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


# ── v3 ────────────────────────────────────────────────────────────────────────────────────────────
# v3 = the v2 tagger plus five labels: UNIV (numbers, symbols, masks), NE (brand / courier / wallet
# names), MIX (Tagalog affix on an English root), OTH (a word on the other-language list) and UNK
# (a token no rule could label). Labels are applied earliest-first:
# UNIV → NE → MIX → OTH → TL / EN tiers → UNK.
# UNK is separate from OTH on purpose: 77.5% of unlabelled tokens are short Tagalog/English words
# (to, in, di, nag) that the tiers skip, so lumping them into OTH would make "other language" mean
# "short word". UNK, like NE and UNIV, counts toward neither language.
# It reads the LID copy made by ``tagenpc.preprocessing.lid_text`` (lowercased, numbers masked).

TL, EN, MIX, NE, OTH, UNIV, UNK = "TL", "EN", "MIX", "NE", "OTH", "UNIV", "UNK"
MASK = "<m>"

# Two e-commerce loanwords that were in no lexicon (counted as English, like the v2 loanwords), and
# frequent 2-3-letter texting forms that no tier labels (v1 skips short tokens), which would
# otherwise all become OTH and inflate the other-language share.
SHORT_ENGLISH = frozenset({"ok", "okay", "pls", "plz", "thx", "ty", "lol"})
SHORT_TAGALOG = frozenset({"nmn", "lng", "kc", "kse", "ksi", "yan", "jan", "dun", "pra", "sna", "tlg", "tlga", "wla", "bka"})
ENGLISH_LEXICON_V3 = frozenset(ENGLISH_LEXICON_V2 | {"item", "sale"} | SHORT_ENGLISH)
TAGALOG_LEXICON_V3 = frozenset(TAGALOG_LEXICON_V2 | SHORT_TAGALOG)

# Brand, courier and e-wallet names seen in the reviews (counts in the 62,366-sentence v1 pool).
# Left out on purpose: shopee (a loanword, counted as EN), and ambiguous common words such as
# dito (Tagalog "here", 915), smart, sun, flash, maya, apple and dove.
BRANDS = frozenset({
    "j&t", "jnt", "lbc", "spx", "ninjavan", "ninja",  # couriers (j&t 123, jnt 65, ninja 19)
    "gcash", "paymaya",                               # e-wallets (gcash 27)
    "lazada", "globe", "tm",                          # platforms / telcos (14, 15, 16)
    "nike", "crocs", "iphone", "logitech", "shein",   # product brands (1-3 each)
})

# Cebuano / Hiligaynon function and common words that are not also Tagalog or English. Left out
# because they collide: nako ("hay nako"), kana, sad, kau, og, man, lagi, kay, siya, wala, salamat,
# cya, ra, nga, mo, kong, ani, akong ("wala akong pic"). The second line was added from the first oth_review sample.
OTHER_LANGUAGE_WORDS = frozenset({
    "kaayo", "kaau", "dili", "ug", "nindot", "gyud", "jud", "diri", "didto", "pud", "bitaw",
    "murag", "maayo", "daghan", "gamay", "dako", "mao", "unta", "gid", "unsa", "lami",
    "kaayu", "ganahan", "imong", "palit", "barato", "tarong", "dugay", "magdugay", "gihapon",
})

# Tagalog verbal affixes that attach to English roots (nag-order, i-ship, pinaorder, nakaka-...)
MIX_AFFIXES = tuple(sorted({
    "nag", "mag", "na", "ma", "i", "pa", "pag", "in", "naka", "maka", "ipa", "ipag", "ka", "pina",
    "pinag", "nai", "mai", "kaka", "nakaka", "makaka", "pagka", "pagkaka", "nata", "mata", "ine",
    "ini", "paki", "naki", "maki", "pang", "mang", "napa", "mapa", "nakapag", "makapag",
}, key=len, reverse=True))

# English verb roots accepted in run-together forms (nagdeliver, natry). Kept to verbs on purpose:
# "ilove" and "ilike" are English "I love" / "I like", not a Tagalog affix on a root.
MIX_ROOTS = frozenset({
    "order", "deliver", "send", "ship", "check", "try", "text", "download", "register", "expire",
    "enjoy", "expect", "pack", "cancel", "refund", "return", "chat", "message", "follow", "update",
    "load", "review", "receive", "wash", "charge", "install", "test", "open", "scan", "pay", "claim",
    "book", "print", "share", "post", "call", "upgrade",
})

# English prefixes written with a hyphen; the whole token is English (pre-order, non-cod)
ENGLISH_PREFIXES = frozenset({"pre", "re", "non", "co", "anti", "multi", "self", "semi", "mini", "ex", "un"})

TOKEN_RE_V3 = re.compile(r"<m>|[a-z]+(?:[&'-][a-z]+)*|\d+")


def _strip_reduplication(root: str) -> list[str]:
    """Root candidates with a reduplicated first syllable removed (oorder → order, sesend → send)."""
    cands = [root]
    if len(root) > 3 and root[0] == root[1]:
        cands.append(root[1:])
    if len(root) > 5 and root[:2] == root[2:4]:
        cands.append(root[2:])
    if len(root) > 7 and root[:3] == root[3:6]:
        cands.append(root[3:])
    return cands


def _is_english_root(root: str, use_langid: bool) -> bool:
    """
    True when ``root`` is an English word: MIX root list, v3 English lexicon, or langid. langid is
    trusted only for roots of 5+ letters: it calls short Tagalog roots such as ``aral`` English.
    """
    for cand in _strip_reduplication(root):
        if cand in MIX_ROOTS or cand in ENGLISH_LEXICON_V3:
            return True
        if use_langid and len(cand) >= 5 and cand not in TAGALOG_LEXICON_V3:
            lang, conf = langid.classify(cand)
            if lang == "en" and conf > -2.0:
                return True
    return False


@lru_cache(maxsize=None)
def _is_mix(token: str) -> bool:
    """
    Tagalog affix on an English root.

    * Hyphenated (``nag-order``, ``i-ship``, ``o-order``, ``napicture-an``): the left part is an
      affix or a reduplicated first syllable of the root, and the root passes the English check
      (lexicon or langid). A Tagalog-only suffix ``-an``/``-in`` on an affixed English word counts too.
    * Run together (``nagdeliver``, ``natry``): only roots in ``MIX_ROOTS``, never a Tagalog lexicon
      word, so ``mahal`` or ``pagod`` can never become MIX.
    """
    if "-" in token:
        left, _, right = token.partition("-")
        if right in {"an", "in", "han", "hin"}:
            return any(left.startswith(a) and _is_english_root(left[len(a):], True) for a in MIX_AFFIXES)
        if left in MIX_AFFIXES or (len(left) <= 3 and right.startswith(left)):
            return _is_english_root(right, True)
        return False
    if token in TAGALOG_LEXICON_V3 or token in ENGLISH_LEXICON_V3:
        return False
    for a in MIX_AFFIXES:
        root = token[len(a):]
        if token.startswith(a) and len(root) >= 3 and any(c in MIX_ROOTS for c in _strip_reduplication(root)):
            return True
    return False


@lru_cache(maxsize=None)
def _tier_label(token: str) -> str | None:
    """
    v2 tiers on one lowercased token (lexicon → affix → langid); "TL", "EN" or None.

    v1's skip of 2–3-letter tokens is kept on purpose: langid has no features for them and returns
    the same score for every short word (``di``, ``nag`` and ``to`` all come out English).
    """
    lab = tag_tokens_v1(token, tagalog_lexicon=TAGALOG_LEXICON_V3, english_lexicon=ENGLISH_LEXICON_V3)
    if not lab:
        return None
    return {"tl": TL, "en": EN}.get(lab[0][1])


def tag_tokens_v3(lid_sentence: str) -> list[tuple[str, str]]:
    """
    Label every token of a LID copy with one of TL, EN, MIX, NE, OTH, UNIV, UNK.

    Args:
        lid_sentence: Output of ``tagenpc.preprocessing.lid_text`` (lowercased, numbers masked).

    Returns:
        (token, label) pairs. Single letters are skipped, as in v1. A hyphenated token that is not
        MIX is split and its parts are labelled separately (``t-shirt`` → ``t`` skipped, ``shirt`` EN).
    """
    out = []
    for token in TOKEN_RE_V3.findall(lid_sentence):
        if token == MASK or token.isdigit():
            out.append((token, UNIV))
        elif token in BRANDS:
            out.append((token, NE))
        elif _is_mix(token):
            out.append((token, MIX))
        elif "-" in token and token.partition("-")[0] in ENGLISH_PREFIXES:
            out.append((token, EN))   # pre-order, re-order, non-cod
        elif "-" in token and token.partition("-")[0] in MIX_AFFIXES:
            out.append((token, TL))   # Tagalog affix on a non-English root: mag-aral, pag-ulan
        elif "-" in token or "&" in token:
            out.extend(tag_tokens_v3(re.sub(r"[&-]", " ", token)))
        elif len(token) < 2:
            continue
        elif token in OTHER_LANGUAGE_WORDS:
            out.append((token, OTH))
        else:
            out.append((token, _tier_label(token.replace("'", "")) or UNK))
    return out


def label_counts(tags: list[tuple[str, str]]) -> dict[str, int]:
    """Number of tokens per v3 label, every label present (zero when absent)."""
    counts = dict.fromkeys((TL, EN, MIX, NE, OTH, UNIV, UNK), 0)
    for _, lab in tags:
        counts[lab] += 1
    return counts


def oth_share(counts: dict[str, int]) -> float:
    """Share of OTH among language-labelled tokens (TL, EN, MIX, OTH); 0 when there are none."""
    lexical = counts[TL] + counts[EN] + counts[MIX] + counts[OTH]
    return counts[OTH] / lexical if lexical else 0.0


def label_from_counts(counts: dict[str, int], k: int = 1, oth_max: float | None = None) -> str:
    """
    Sentence label from v3 token counts.

    Args:
        counts: Output of ``label_counts``.
        k: Minimum tokens of each language (MIX counts toward both). The corpus uses k = 1.
        oth_max: Sentences whose OTH share is above this are ``other_lang``; None skips the check.

    Returns:
        "other_lang", "taglish", "pure_tl", "pure_en" or "undetermined" (no TL or EN, or a tie
        below k).
    """
    if oth_max is not None and oth_share(counts) > oth_max:
        return "other_lang"
    n_tl, n_en = counts[TL] + counts[MIX], counts[EN] + counts[MIX]
    if min(n_tl, n_en) >= k:
        return "taglish"
    # Not Taglish at this k: label by the language that has more tokens (k > 1 only matters for
    # the sensitivity table, where a 3-TL + 1-EN sentence counts as Tagalog).
    if n_tl > n_en:
        return "pure_tl"
    if n_en > n_tl:
        return "pure_en"
    return "undetermined"


def detect_v3(lid_sentence: str, k: int = 1, oth_max: float | None = None) -> str:
    """Sentence label from detector v3 (see ``label_from_counts``) for one LID copy."""
    return label_from_counts(label_counts(tag_tokens_v3(lid_sentence)), k=k, oth_max=oth_max)
