"""Shared repository paths, resolved from any working directory.

Notebooks import these instead of re-deriving the root. A notebook's own tables and figures go in
``results/`` and ``figures/`` next to it (Jupyter and nbconvert run it from its own folder).
"""

from pathlib import Path


def _find_root(start: Path) -> Path:
    """Nearest ancestor of ``start`` (inclusive) that holds ``pyproject.toml``."""
    for p in (start, *start.parents):
        if (p / "pyproject.toml").exists():
            return p
    raise FileNotFoundError("pyproject.toml not found above " + str(start))


ROOT = _find_root(Path(__file__).resolve())

DATA = ROOT / "data"
RAW = DATA / "raw"
ANNOTATIONS = RAW / "annotations"
EXTERNAL = DATA / "external"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
CORPUS = ROOT / "corpus"
RUN_MANIFEST = DATA / "run_manifest.json"
