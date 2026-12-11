"""Word-level language identifier (v2): a learned FIL / ENG / OTH token classifier.

The model is trained in ``notebooks/02-language-identification/02-word-lid-training.ipynb`` and
saved to ``outputs/models/word_lid.joblib``. A sentence is Taglish when at least one token is
FIL and at least one is ENG; OTH tokens (names, brands, interjections, noise) are ignored.
"""

import re
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from tagenpc.features import orthographic_matrix
from tagenpc.lid_v1 import sentence_label_from_tags

# Alphabetic words, keeping internal hyphens/apostrophes so "pina-explain" stays one token
TOKEN_RE = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")
LABELS = ("FIL", "ENG", "OTH")


def tokenize(sentence: str, min_len: int = 2) -> list[str]:
    """
    Split a sentence into the word tokens the v2 detector labels.

    Args:
        sentence: Raw sentence text.
        min_len: Drop tokens shorter than this.

    Returns:
        Tokens in order of appearance.
    """
    return [t for t in TOKEN_RE.findall(sentence) if len(t) >= min_len]


class _Lowercase(BaseEstimator, TransformerMixin):
    """Lowercase tokens before character n-grams (picklable, unlike a lambda)."""

    def fit(self, X, y=None):  # noqa: N803 - sklearn signature
        return self

    def transform(self, X):  # noqa: N803 - sklearn signature
        return [str(t).lower() for t in X]


def build_pipeline(
    use_char_ngrams: bool = True,
    use_orthographic: bool = True,
    classifier: BaseEstimator | None = None,
    seed: int = 42,
) -> Pipeline:
    """
    Build the token classifier; feature groups can be switched off for the ablation.

    Args:
        use_char_ngrams: Include TF-IDF character 1-5-grams.
        use_orthographic: Include the orthographic/morphological block from ``tagenpc.features``.
        classifier: Estimator to fit; defaults to class-balanced logistic regression.
        seed: Random state for the default classifier.

    Returns:
        Unfitted sklearn Pipeline mapping token strings to FIL / ENG / OTH.
    """
    parts = []
    if use_char_ngrams:
        parts.append((
            "char",
            Pipeline([
                ("lower", _Lowercase()),
                ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 5), sublinear_tf=True, min_df=2)),
            ]),
        ))
    if use_orthographic:
        parts.append((
            "ortho",
            Pipeline([
                ("feats", FunctionTransformer(orthographic_matrix)),
                ("scale", StandardScaler()),
            ]),
        ))
    if not parts:
        raise ValueError("At least one feature group is required")
    if classifier is None:
        classifier = LogisticRegression(C=4.0, class_weight="balanced", max_iter=5000, random_state=seed)
    return Pipeline([("features", FeatureUnion(parts)), ("clf", classifier)])


def load_model(path: Path) -> Pipeline:
    """
    Load a fitted token classifier saved with joblib.

    Args:
        path: Location of ``word_lid.joblib``.

    Returns:
        The fitted Pipeline.
    """
    return joblib.load(path)


def tag_sentences(sentences: list[str], model: Pipeline) -> list[list[tuple[str, str]]]:
    """
    Tag every token of every sentence in one batched prediction.

    Args:
        sentences: Raw sentence texts.
        model: Fitted Pipeline from ``build_pipeline``.

    Returns:
        One list of (token, label) pairs per sentence.
    """
    token_lists = [tokenize(s) for s in sentences]
    flat = [t for toks in token_lists for t in toks]
    preds = model.predict(np.array(flat, dtype=object)) if flat else []
    out, i = [], 0
    for toks in token_lists:
        out.append(list(zip(toks, preds[i : i + len(toks)])))
        i += len(toks)
    return out


def sentence_labels(sentences: list[str], model: Pipeline) -> list[str]:
    """
    Sentence labels ("taglish", "pure_tl", "pure_en", "undetermined") from v2 token tags.

    Args:
        sentences: Raw sentence texts.
        model: Fitted Pipeline from ``build_pipeline``.

    Returns:
        One label per sentence.
    """
    return [sentence_label_from_tags([lab for _, lab in tags]) for tags in tag_sentences(sentences, model)]
