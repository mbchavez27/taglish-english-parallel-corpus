"""The run manifest keeps earlier steps when a new one is recorded."""

import json

from tagenpc.manifest import record_run


def test_record_run_merges_steps(tmp_path):
    path = tmp_path / "run_manifest.json"
    record_run("a", {"m1": "rev1"}, {"batch_size": 8}, path=path)
    record_run("b", {"m2": "rev2"}, {"device": "cpu"}, path=path)
    record_run("a", {"m1": "rev3"}, {"batch_size": 16}, path=path)
    manifest = json.loads(path.read_text())
    assert set(manifest) == {"a", "b"}
    assert manifest["a"]["models"] == {"m1": "rev3"} and manifest["a"]["params"]["batch_size"] == 16
    assert manifest["b"]["params"] == {"device": "cpu"}
