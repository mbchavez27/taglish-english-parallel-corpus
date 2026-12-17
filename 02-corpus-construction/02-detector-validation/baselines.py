"""Phase 2 · Token-level LID baselines (stage 02-corpus-construction / 02-detector-validation).

Labels every token of the sampled sentences with two off-the-shelf language identifiers, GlotLID
and fastText ``lid.176``, so ``evaluate.py score`` can score them with the same sentence rule as the
detector (≥ 1 Tagalog and ≥ 1 English token). The predictions are frozen in ``data/interim/``, so the
evaluation never needs the models or the network. Tokens are the detector's own tokens (the same
``lid_text`` copy and tokeniser), minus numbers, the number mask and single letters.

    in:  data/raw/annotations/keys/detector_validation_key.csv, data/processed/candidate-pool.csv
         models: GlotLID (cis-lmu/glotlid on the Hugging Face Hub), fastText lid.176.bin
    out: data/interim/detector_baseline_tokens.csv  (system, sentence_id, token, lang; hashed)

Needs the optional dependency group (it is not in `make setup`):

    uv sync --group baselines
    uv run python 02-corpus-construction/02-detector-validation/baselines.py
"""

import argparse
import urllib.request
from pathlib import Path

import pandas as pd

from tagenpc.detector import MASK, TOKEN_RE
from tagenpc.paths import ANNOTATIONS, INTERIM, PROCESSED
from tagenpc.preprocessing import lid_text

STAGE = Path(__file__).resolve().parent
KEY_PATH = ANNOTATIONS / "keys" / "detector_validation_key.csv"
OUT = INTERIM / "detector_baseline_tokens.csv"
MODELS = STAGE / "models"   # git-ignored (*/*/models/)

LID176_URL = "https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.bin"
GLOTLID_REPO, GLOTLID_FILE = "cis-lmu/glotlid", "model.bin"
# Model label → "tl" / "en"; every other language is kept as "other".
LANG_MAP = {
    "fasttext-lid176": {"__label__tl": "tl", "__label__en": "en"},
    "glotlid": {"__label__tgl_Latn": "tl", "__label__fil_Latn": "tl", "__label__eng_Latn": "en"},
}


def load_models() -> dict:
    """Download the two models once into ``models/`` and load them."""
    import fasttext
    from huggingface_hub import hf_hub_download

    MODELS.mkdir(parents=True, exist_ok=True)
    lid176 = MODELS / "lid.176.bin"
    if not lid176.exists():
        urllib.request.urlretrieve(LID176_URL, lid176)
    glot = hf_hub_download(GLOTLID_REPO, GLOTLID_FILE, cache_dir=MODELS)
    return {"fasttext-lid176": fasttext.load_model(str(lid176)), "glotlid": fasttext.load_model(glot)}


def tokens(sentence: str) -> list[str]:
    """The detector's tokens that a word-level LID can judge: no numbers, mask or single letters."""
    return [t for t in TOKEN_RE.findall(lid_text(sentence)) if t != MASK and not t.isdigit() and len(t) >= 2]


def predict(models: dict, sentences: pd.DataFrame) -> pd.DataFrame:
    """Top-1 language of every token under every model, mapped to tl / en / other."""
    rows = []
    for system, model in models.items():
        mapping = LANG_MAP[system]
        for sid, sentence in sentences.itertuples(index=False):
            toks = tokens(sentence)
            if not toks:
                continue
            labels, _ = model.predict(toks, k=1)
            for tok, lab in zip(toks, labels):
                rows.append({"system": system, "sentence_id": sid, "token": tok, "lang": mapping.get(lab[0], "other")})
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--pool", type=Path, default=PROCESSED / "candidate-pool.csv")
    parser.add_argument("--key", type=Path, default=KEY_PATH)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()

    key = pd.read_csv(args.key, keep_default_na=False)
    pool = pd.read_csv(args.pool, keep_default_na=False)
    sentences = pool.loc[pool["sentence_id"].isin(key.loc[key["is_control"].astype(str) != "True", "sentence_id"]),
                         ["sentence_id", "sentence"]].sort_values("sentence_id")
    out = predict(load_models(), sentences)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False)
    share = out.groupby("system")["lang"].value_counts(normalize=True).round(3).unstack()
    print(f"Wrote {len(out)} token predictions for {sentences.shape[0]} sentences → {args.out.name}\n")
    print(share.to_string())


if __name__ == "__main__":
    main()
