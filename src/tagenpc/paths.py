"""Repository paths, resolved from any working directory (notebooks import these instead of
re-deriving the root)."""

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
RESULTS = ROOT / "outputs" / "results"
FIGURES = ROOT / "outputs" / "figures"
