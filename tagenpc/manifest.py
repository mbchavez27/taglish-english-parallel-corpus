"""Record how each model-based step was run, in ``data/run_manifest.json``.

Model outputs (silver labels, drafts, translations) are frozen and hashed instead of regenerated, so
the manifest is what tells a reader which model, revision, device and settings produced them. Each
step writes one entry; later runs of other steps keep earlier entries.
"""

import json
import platform
from datetime import datetime, timezone
from pathlib import Path

from tagenpc.paths import RUN_MANIFEST


def record_run(step: str, models: dict[str, str], params: dict, path: Path = RUN_MANIFEST) -> dict:
    """
    Merge one step's entry into the manifest and return it.

    Args:
        step: Script name, e.g. ``"silver_sentiment"``. A re-run replaces that step's entry.
        models: Model id → pinned revision (or file hash).
        params: Settings that shaped the output (device, batch size, decoding, …).
        path: Manifest file.

    Returns:
        The entry written for this step.
    """
    entry = {
        "models": models,
        "params": params,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "recorded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        import torch
        import transformers
        entry["libraries"] = {"torch": torch.__version__, "transformers": transformers.__version__}
    except ImportError:  # steps without the ML stack
        pass
    manifest = json.loads(path.read_text()) if path.exists() else {}
    manifest[step] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return entry
