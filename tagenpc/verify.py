"""Check (or record) SHA-256 checksums of the raw inputs, frozen model outputs and deterministic results.

Usage:
    uv run python -m tagenpc.verify           # verify against checksums.sha256
    uv run python -m tagenpc.verify --update  # rewrite checksums.sha256 from the current files

Tracked: everything under data/ and corpus/ (folder READMEs and placeholders excluded), plus the
deterministic result tables listed in TRACKED_GLOBS. Model-score tables are hashed as frozen files in
data/interim/; tables computed from them on the fly are not, because floating-point results can
differ in the last digits across CPUs and library builds.
"""

import argparse
import hashlib
import sys
from pathlib import Path

from tagenpc.paths import ROOT

MANIFEST = ROOT / "checksums.sha256"

# Everything whose bytes must be identical on every machine
TRACKED_GLOBS = [
    "data/**/*",
    "corpus/**/*",
    # Deterministic result tables, added as each phase lands (its SPEC's "Hashed" column)
    "01-preprocessing/01-candidate-pool/results/*.csv",
    "02-corpus-construction/02-detector-validation/results/detector_[vsacb]*.csv",  # validation, strata, agreement, controls, ablation, baselines
    "02-corpus-construction/03-parallel-set/results/silver_class_counts.csv",
]

# Folder notes and placeholders are documentation, not data
IGNORED_NAMES = {"README.md", ".gitkeep", ".DS_Store", "run_manifest.json"}


def sha256(path: Path) -> str:
    """Hex SHA-256 of a file, read in 1 MiB chunks."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tracked_files() -> list[Path]:
    """All files matched by TRACKED_GLOBS, sorted for a stable manifest."""
    files = {
        p for pattern in TRACKED_GLOBS for p in ROOT.glob(pattern)
        if p.is_file() and p.name not in IGNORED_NAMES
    }
    return sorted(files)


def update() -> None:
    lines = [f"{sha256(p)}  {p.relative_to(ROOT).as_posix()}" for p in tracked_files()]
    MANIFEST.write_text("\n".join(lines) + "\n")
    print(f"Wrote {len(lines)} checksums to {MANIFEST.relative_to(ROOT)}")


def verify() -> int:
    expected = dict(
        reversed(line.split("  ", 1)) for line in MANIFEST.read_text().splitlines() if line.strip()
    )
    failures = 0
    for rel, digest in sorted(expected.items()):
        path = ROOT / rel
        if not path.exists():
            print(f"MISSING  {rel}")
            failures += 1
        elif sha256(path) != digest:
            print(f"CHANGED  {rel}")
            failures += 1
        else:
            print(f"ok       {rel}")
    untracked = {p.relative_to(ROOT).as_posix() for p in tracked_files()} - set(expected)
    for rel in sorted(untracked):
        print(f"NEW      {rel} (not in manifest)")
        failures += 1
    if failures:
        print(f"\n{failures} problem(s) against {MANIFEST.name}.")
        return 1
    print(f"\nAll {len(expected)} files match {MANIFEST.name}.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--update", action="store_true", help="rewrite the manifest instead of checking it")
    args = parser.parse_args()
    if args.update:
        update()
    else:
        sys.exit(verify())
