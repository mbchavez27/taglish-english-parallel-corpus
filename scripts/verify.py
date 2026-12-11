"""Check (or record) SHA-256 checksums of the raw inputs, frozen API outputs and deterministic results.

Usage:
    uv run python scripts/verify.py           # verify against checksums.sha256
    uv run python scripts/verify.py --update  # rewrite checksums.sha256 from the current files

Model-based outputs are not hashed: the alignment metrics and benchmark tables, the word-level
language-ID model and everything it labels (``*-v2.csv``, detector comparison tables). Their
floating-point results can differ in the last digits across CPUs and library builds.
"""

import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "checksums.sha256"

# Everything whose bytes must be identical on every machine
TRACKED_GLOBS = [
    "data/raw/**/*",
    "data/external/**/*.csv",
    "data/interim/*.csv",
    "data/processed/*.csv",
    "corpus/tagenpc.csv",
    "outputs/results/corpus_statistics.csv",
    "outputs/results/translation_validation_iaa.csv",
    "outputs/results/detection_reliability_summary.csv",
]

# Model-labelled files that a glob above would otherwise pick up
EXCLUDED_GLOBS = [
    "data/processed/*-v2.csv",
]


def sha256(path: Path) -> str:
    """Hex SHA-256 of a file, read in 1 MiB chunks."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tracked_files() -> list[Path]:
    """All files matched by TRACKED_GLOBS, sorted for a stable manifest."""
    files = {p for pattern in TRACKED_GLOBS for p in ROOT.glob(pattern) if p.is_file()}
    files -= {p for pattern in EXCLUDED_GLOBS for p in ROOT.glob(pattern)}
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
