"""Phase 0 · Plot the CMI distribution of the candidate pool's Taglish sentences.

Reads the pool written by ``build_pool.py`` and saves a histogram of the code-mixing index with the
``mix_bin`` cut points (20 and 40) marked. Spikes at 20, 25, 33.3, 40 and 50 are exact fractions of
short sentences, as expected for 5–25-word sentences.

Run:
    uv run python 01-preprocessing/01-candidate-pool/plot_cmi.py \\
        --input data/processed/candidate-pool.csv \\
        --output 01-preprocessing/01-candidate-pool/figures/cmi_distribution.png
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from tagenpc.cmi import MIX_BIN_CUTS  # noqa: E402
from tagenpc.paths import PROCESSED  # noqa: E402

STAGE = Path(__file__).resolve().parent


def plot_cmi(pool: pd.DataFrame, output: Path) -> None:
    """Histogram of CMI over Taglish sentences, with dashed lines at the mix_bin cut points."""
    cmi = pool.loc[pool["detector_label"] == "taglish", "cmi"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.hist(cmi, bins=50, color="#4C72B0")
    for cut in MIX_BIN_CUTS:
        ax.axvline(cut, color="black", linestyle="--", linewidth=1)
    ax.set_xlabel("CMI (0 = monolingual, 50 = even split)")
    ax.set_ylabel("Taglish sentences")
    ax.set_title("Code-mixing index of the candidate pool")
    fig.tight_layout()
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--input", type=Path, default=PROCESSED / "candidate-pool.csv", help="candidate pool CSV")
    parser.add_argument("--output", type=Path, default=STAGE / "figures" / "cmi_distribution.png", help="figure path")
    args = parser.parse_args()
    plot_cmi(pd.read_csv(args.input, keep_default_na=False), args.output)
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
