"""Thin-tube study of the out-of-phase sensitivity (examples/np_tubes.py)."""

import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _module():
    spec = importlib.util.spec_from_file_location("np_tubes", ROOT / "examples" / "np_tubes.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_committed_results_are_current():
    assert _module().main(["check"]) == 0


def test_specimen_file_and_geometry():
    module = _module()
    data = json.loads((ROOT / "examples/data/np_sensitivity/specimens.json").read_text("utf-8"))
    for name, spec in data["datasets"].items():
        assert spec["group"] in module.GROUP_LABEL, name
        assert spec["evidence"], name
        geo = module.geometry(spec)
        if spec["group"] == "thin_tube":
            assert geo["t_over_rm"] <= 0.2, name
            assert 0.9 < geo["mean_radius_scale"] < 1.0, name
    fabest = module.geometry(data["datasets"]["42CrMo4_FABEST"])
    assert fabest["mean_radius_scale"] == (8.1 + 7.0) / (2 * 8.1)
