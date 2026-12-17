"""Token-level Taglish detector.

Every token of a sentence's LID copy (``tagenpc.preprocessing.lid_text``) gets one label, earliest
rule first:

* ``UNIV``: the number mask or a number.
* ``NE``: a brand, courier or e-wallet on the reviewed ``BRANDS`` list.
* ``MIX``: a Tagalog affix on an English root (``nag-order``, ``nagdeliver``).
* ``TL`` / ``EN``: three tiers, lexicon → Tagalog affixes → ``langid`` restricted to Tagalog and
  English.
* ``UNK``: anything no rule labels (mostly 2–3-letter words the tiers skip).

A sentence is Taglish when it has at least k Tagalog and k English tokens (``MIX`` counts toward
both; the corpus uses k = 1). Other Philippine languages are not detected: the corpus is
Tagalog–English only, and human judgements reject such sentences.
"""

import re
from functools import lru_cache

import langid

# Lexicons (tier 1). E-commerce loanwords (seller, order, shopee, item, …) count as English.
_TAGALOG_WORDS = {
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
    # Spanish loanwords fully integrated into Filipino
    "presyo", "piso", "barya", "libre", "gratis", "luto", "mesa",
    "silla", "kwarto", "banyo", "sala", "diyos", "santo", "santa",
}

_ENGLISH_WORDS = {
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
    # E-commerce loanwords
    "baby", "order", "seller", "rider", "shopee", "item", "sale",
}

# Frequent 2–3-letter texting forms. The tiers skip short tokens, so without these they would be UNK.
SHORT_ENGLISH = frozenset({"ok", "okay", "pls", "plz", "thx", "ty", "lol"})
SHORT_TAGALOG = frozenset({"nmn", "lng", "kc", "kse", "ksi", "yan", "jan", "dun", "pra", "sna", "tlg", "tlga", "wla", "bka"})
TAGALOG_LEXICON = frozenset(_TAGALOG_WORDS | SHORT_TAGALOG)
ENGLISH_LEXICON = frozenset(_ENGLISH_WORDS | SHORT_ENGLISH)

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


TL, EN, MIX, NE, UNIV, UNK = "TL", "EN", "MIX", "NE", "UNIV", "UNK"
MASK = "<m>"
LABELS = (TL, EN, MIX, NE, UNIV, UNK)

# Brand, courier and e-wallet names seen in the reviews (counts are sentence occurrences).
# Left out on purpose: shopee (a loanword, counted as EN), and ambiguous common words such as
# dito (Tagalog "here", 915), smart, sun, flash, maya, apple and dove.
BRANDS = frozenset({
    "j&t", "jnt", "lbc", "spx", "ninjavan", "ninja",  # couriers (j&t 123, jnt 65, ninja 19)
    "gcash", "paymaya",                               # e-wallets (gcash 27)
    "lazada", "globe", "tm",                          # platforms / telcos (14, 15, 16)
    "nike", "crocs", "iphone", "logitech", "shein",   # product brands (1-3 each)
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

TOKEN_RE = re.compile(r"<m>|[a-z]+(?:[&'-][a-z]+)*|\d+")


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
    True when ``root`` is an English word: MIX root list, English lexicon, or langid. langid is
    trusted only for roots of 5+ letters: it calls short Tagalog roots such as ``aral`` English.
    """
    for cand in _strip_reduplication(root):
        if cand in MIX_ROOTS or cand in ENGLISH_LEXICON:
            return True
        if use_langid and len(cand) >= 5 and cand not in TAGALOG_LEXICON:
            lang, conf = langid.classify(cand)
            if lang == "en" and conf > -2.0:
                return True
    return False


@lru_cache(maxsize=None)
def _is_mix(token: str, use_langid: bool = True) -> bool:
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
            return any(left.startswith(a) and _is_english_root(left[len(a):], use_langid) for a in MIX_AFFIXES)
        if left in MIX_AFFIXES or (len(left) <= 3 and right.startswith(left)):
            return _is_english_root(right, use_langid)
        return False
    if token in TAGALOG_LEXICON or token in ENGLISH_LEXICON:
        return False
    for a in MIX_AFFIXES:
        root = token[len(a):]
        if token.startswith(a) and len(root) >= 3 and any(c in MIX_ROOTS for c in _strip_reduplication(root)):
            return True
    return False


_ALPHA_RE = re.compile(r"[a-zA-Z]+")


@lru_cache(maxsize=None)
def _tier_label(
    token: str, use_lexicon: bool = True, use_affixes: bool = True, use_langid: bool = True, min_langid_len: int = 4
) -> str | None:
    """
    Tiers on one lowercased token: lexicon → Tagalog affixes → langid. "TL", "EN" or None.

    Only the first alphabetic run of 2+ letters is judged. Tokens shorter than ``min_langid_len``
    are not sent to langid on purpose: it has no features for 2–3-letter strings and returns the
    same score for every one (``di``, ``nag`` and ``to`` would all come out English).
    """
    runs = [r for r in _ALPHA_RE.findall(token) if len(r) >= 2]
    if not runs:
        return None
    word = runs[0].lower()
    if use_lexicon and word in TAGALOG_LEXICON:
        return TL
    if use_lexicon and word in ENGLISH_LEXICON:
        return EN
    if use_affixes and len(word) >= 5 and _TL_AFFIXES.match(word):
        return TL
    if use_langid and len(word) >= min_langid_len:
        lang, conf = langid.classify(runs[0])
        if lang == "tl":
            return TL
        if lang == "en" and conf > -2.0:
            return EN
    return None


def tag_tokens(
    lid_sentence: str,
    *,
    use_lexicon: bool = True,
    use_affixes: bool = True,
    use_langid: bool = True,
    min_langid_len: int = 4,
    use_mix: bool = True,
    use_ne: bool = True,
) -> list[tuple[str, str]]:
    """
    Label every token of a LID copy with one of TL, EN, MIX, NE, UNIV, UNK.

    Args:
        lid_sentence: Output of ``tagenpc.preprocessing.lid_text`` (lowercased, numbers masked).
        use_lexicon, use_affixes, use_langid: Switch a tier off, for the ablation.
        min_langid_len: Shortest token sent to langid.
        use_mix: When False, affixed English words are not MIX; they go through the other rules
            (a hyphenated one is split, a run-together one goes to the tiers).
        use_ne: When False, brand names are not set aside as NE; they go to the tiers.

    The defaults are the frozen detector; the switches exist only for the Phase 2 ablation.

    Returns:
        (token, label) pairs. Single letters are skipped. A hyphenated token that is not
        MIX is split and its parts are labelled separately (``t-shirt`` → ``t`` skipped, ``shirt`` EN).
    """
    tier_opts = {"use_lexicon": use_lexicon, "use_affixes": use_affixes, "use_langid": use_langid,
                 "min_langid_len": min_langid_len}
    opts = {**tier_opts, "use_mix": use_mix, "use_ne": use_ne}
    out = []
    for token in TOKEN_RE.findall(lid_sentence):
        if token == MASK or token.isdigit():
            out.append((token, UNIV))
        elif use_ne and token in BRANDS:
            out.append((token, NE))
        elif use_mix and _is_mix(token, use_langid):
            out.append((token, MIX))
        elif "-" in token and token.partition("-")[0] in ENGLISH_PREFIXES:
            out.append((token, EN))   # pre-order, re-order, non-cod
        elif use_mix and "-" in token and token.partition("-")[0] in MIX_AFFIXES:
            out.append((token, TL))   # Tagalog affix on a non-English root: mag-aral, pag-ulan
        elif "-" in token or "&" in token:
            out.extend(tag_tokens(re.sub(r"[&-]", " ", token), **opts))
        elif len(token) < 2:
            continue
        else:
            out.append((token, _tier_label(token.replace("'", ""), **tier_opts) or UNK))
    return out


def label_counts(tags: list[tuple[str, str]]) -> dict[str, int]:
    """Number of tokens per label, every label present (zero when absent)."""
    counts = dict.fromkeys(LABELS, 0)
    for _, lab in tags:
        counts[lab] += 1
    return counts


def label_from_counts(counts: dict[str, int], k: int = 1) -> str:
    """
    Sentence label from token counts.

    Args:
        counts: Output of ``label_counts``.
        k: Minimum tokens of each language (MIX counts toward both). The corpus uses k = 1.

    Returns:
        "taglish", "pure_tl", "pure_en" or "undetermined" (no TL or EN, or a tie
        below k).
    """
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


def detect(lid_sentence: str, k: int = 1) -> str:
    """Sentence label (see ``label_from_counts``) for one LID copy."""
    return label_from_counts(label_counts(tag_tokens(lid_sentence)), k=k)
