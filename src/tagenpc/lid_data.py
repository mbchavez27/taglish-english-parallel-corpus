"""Word-level training data for the v2 language identifier.

PinoyBot words (github.com/mbchavez27/pinoybot, MIT) plus, once labelled, the Shopee token gold
from ``notebooks/02-language-identification/01-token-annotation-sample.ipynb``.
"""

from pathlib import Path

import pandas as pd

from tagenpc.lid_v2 import LABELS, TOKEN_RE

SHOPEE_WEIGHT = 5.0  # an in-domain Shopee token counts five times a PinoyBot token


def load_word_training_data(root: Path) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    """
    Training words and the held-out Shopee token test split.

    PinoyBot rows are restricted to what ``tagenpc.lid_v2.tokenize`` emits (alphabetic, two or more
    letters). Shopee ``CS`` tokens are kept in the test split but not trained on.

    Args:
        root: Repository root.

    Returns:
        (train, shopee_test). ``train`` has token / label / group / source / weight columns;
        ``shopee_test`` is None until ``data/raw/annotations/token_lid.csv`` exists.
    """
    pb = pd.read_csv(root / "data" / "external" / "pinoybot" / "final_annotations.csv").dropna(subset=["word"])
    pb["word"] = pb["word"].astype(str)
    pb = pb[pb["word"].str.fullmatch(TOKEN_RE.pattern) & (pb["word"].str.len() >= 2)]
    train = pd.DataFrame({
        "token": pb["word"], "label": pb["label"], "group": "pb-" + pb["sentence_id"].astype(str),
        "source": "pinoybot", "weight": 1.0,
    })

    gold_path = root / "data" / "raw" / "annotations" / "token_lid.csv"
    if not gold_path.exists():
        return train.reset_index(drop=True), None

    sg = pd.read_csv(gold_path, encoding="utf-8-sig").dropna(subset=["label"])
    sg["label"] = sg["label"].astype(str).str.strip().str.upper()
    bad = sg.loc[~sg["label"].isin([*LABELS, "CS"]), "label"].unique()
    if len(bad):
        raise ValueError(f"Unknown token labels in {gold_path.name}: {bad}")
    sg_train = sg[(sg["split"] == "train") & (sg["label"] != "CS")]
    train = pd.concat([train, pd.DataFrame({
        "token": sg_train["token"], "label": sg_train["label"],
        "group": "sh-" + sg_train["sent_index"].astype(str), "source": "shopee", "weight": SHOPEE_WEIGHT,
    })], ignore_index=True)
    return train, sg[sg["split"] == "test"].reset_index(drop=True)
