"""sqrt(J2,a) rule of the invariant criteria: MCC (default) or MCE (Papuga et al. 2021, Eq. 57)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from multifat.eval.j2_amplitude_option import (
    SELECTIONS,
    apply_j2_amplitude,
    j2_rule,
    resolved_j2_rule,
)
from multifat.models.invariant_methods.crossland import crossland_index
from multifat.models.invariant_methods.sines import sines_index
from multifat.models.invariant_methods.stress_invariants import sqrt_j2_amplitude
from multifat.models.registry import base_models, get_models

Z = np.zeros((3, 3))


def axial_torsion(sigma_a, tau_a, delta_deg):
    """Importer slots: axial sigma_yy = sigma_a sin wt, torsion tau_xy = tau_a sin(wt - delta)."""
    d = np.radians(delta_deg)
    S_sin, S_cos = np.zeros((3, 3)), np.zeros((3, 3))
    S_sin[1, 1] = sigma_a
    S_sin[0, 1] = S_sin[1, 0] = tau_a * np.cos(d)
    S_cos[0, 1] = S_cos[1, 0] = -tau_a * np.sin(d)
    return S_sin, S_cos


def test_selections():
    assert SELECTIONS == ("method_default", "mcc", "mce")
    assert j2_rule("method_default") is None and j2_rule("mce") == "mce"
    with pytest.raises(ValueError):
        j2_rule("rss")
    with pytest.raises(ValueError):
        sqrt_j2_amplitude(Z, Z, "rss")


def test_models_exposing_the_rule_and_default():
    exposing = sorted(n for n, m in base_models().items() if hasattr(m, "np_j2_rule"))
    assert exposing == ["CROSSLAND", "SINES"]
    assert all(resolved_j2_rule(m) == "mcc" for m in get_models(exposing))
    (fin,) = get_models(["FIN"])
    assert apply_j2_amplitude(fin, "mce") is False and resolved_j2_rule(fin) is None


def test_selection_does_not_leak_into_new_instances():
    (model,) = get_models(["CROSSLAND"])
    assert apply_j2_amplitude(model, "mce") and model.np_j2_rule == "mce"
    (fresh,) = get_models(["CROSSLAND"])
    assert fresh.np_j2_rule == "mcc"


@pytest.mark.parametrize("delta", [0, 30, 45, 60, 90, 135, 180])
def test_eq81_crossland_mce_is_phase_independent(delta):
    """Papuga, Cízová & Karolczuk (2021), Eq. (81): sqrt(J2,a) = sqrt(sigma_a^2/3 + tau_a^2)."""
    f, t, s, tau = 400.0, 260.0, 250.0, 95.0
    S_sin, S_cos = axial_torsion(s, tau, delta)
    kappa = 3 * t / f - np.sqrt(3)
    sigma_H_a = s / 3.0
    expected = (np.sqrt(s**2 / 3 + tau**2) + kappa * sigma_H_a) / t
    assert crossland_index(Z, S_sin, S_cos, f, t, "mce") == pytest.approx(expected, rel=1e-12)
    mcc = crossland_index(Z, S_sin, S_cos, f, t)
    if delta in (0, 180):
        assert mcc == pytest.approx(expected, rel=1e-12)
    else:
        assert mcc < expected  # the hypersphere radius is the major semi-axis only


@pytest.mark.parametrize("ratio", [0.0, 0.5, 2.0])
def test_rules_coincide_on_proportional_paths_so_the_calibration_is_shared(ratio):
    S_sin, S_cos = axial_torsion(300.0, 300.0 * ratio, 0.0)
    mean = np.diag([0.0, 50.0, 0.0])
    for rule in ("mcc", "mce"):
        assert sqrt_j2_amplitude(S_sin, S_cos, rule) == pytest.approx(
            np.sqrt(300.0**2 / 3 + (300.0 * ratio) ** 2), rel=1e-12
        )
    assert sines_index(mean, S_sin, S_cos, 260.0, 0.6, "mce") == pytest.approx(
        sines_index(mean, S_sin, S_cos, 260.0, 0.6), rel=1e-12
    )


def test_the_model_follows_its_rule():
    S_sin, S_cos = axial_torsion(250.0, 95.0, 90.0)
    S0, S1 = S_sin, -S_sin  # the harmonics are passed explicitly
    harmonics = {"S_mean": Z, "S_sin": S_sin, "S_cos": S_cos}
    params = {"Sigm1": 400.0, "Taum1": 260.0, "Su": 900.0}
    for name in ("CROSSLAND", "SINES"):
        (m,) = get_models([name])
        default = m.evaluate_case(S0=S0, E0=Z, S1=S1, E1=Z, params=params, harmonics=harmonics)
        apply_j2_amplitude(m, "mce")
        mce = m.evaluate_case(S0=S0, E0=Z, S1=S1, E1=Z, params=params, harmonics=harmonics)
        assert mce.values[""] > default.values[""]


def test_run_cli_labels_the_output_and_writes_the_sidecar(tmp_path, monkeypatch):
    """multifat-run --j2-amplitude mce writes CROSSLAND.j2_mce_<material>.csv with a sidecar."""
    from multifat.cli import run as runmod

    # cli() stores its options in module globals: restore them after the test
    for name in ("J2_AMPLITUDE", "MODEL_NAME", "MATERIAL_NAME", "RESULTS_DIR", "MAKE_PLOTS"):
        monkeypatch.setattr(runmod, name, getattr(runmod, name))

    runmod.cli(
        [
            "--model",
            "CROSSLAND",
            "--material",
            "42CrMo4_FABEST",
            "--results-dir",
            str(tmp_path),
            "--no-plots",
            "--j2-amplitude",
            "mce",
        ]
    )
    csv = tmp_path / "CROSSLAND.j2_mce_42CrMo4_FABEST.csv"
    assert csv.is_file()
    meta = json.loads(csv.with_suffix(".meta.json").read_text(encoding="utf-8"))
    assert meta["j2_selected_option"] == "mce" and meta["j2_rule"] == "mce"
    assert "resolved_algorithm" not in meta  # no shear amplitude was selected


def test_pipeline_labels_life_and_limit_outputs(tmp_path):
    """multifat-pipeline --j2-amplitude mce: life and fatigue-limit outputs carry the rule."""
    import pandas as pd

    from multifat.cli.pipeline import run_workbook

    for workbook in ("Experimental_Data/5_34Cr4.xlsx", "Experimental_Data/16_42CrMo4_FABEST.xlsx"):
        outcomes = run_workbook(
            Path(workbook), models=["CROSSLAND"], results_dir=tmp_path, j2_amplitude="mce"
        )
        assert all(o.status == "ok" for o in outcomes), outcomes
    fi = pd.read_csv(tmp_path / "FatigueLimit" / "CROSSLAND.j2_mce_34Cr4_FI.csv")
    assert set(fi["Model"] if "Model" in fi else fi.iloc[:, 1]) == {"CROSSLAND.j2_mce"}
    life = pd.read_csv(tmp_path / "CROSSLAND.j2_mce_42CrMo4_FABEST.csv")
    assert set(life["Method"]) == {"CROSSLAND.j2_mce"}
    for material in ("34Cr4", "42CrMo4_FABEST"):
        record = json.loads((tmp_path / f"{material}_calibration.json").read_text("utf-8"))
        assert record["provenance"]["settings"]["j2_amplitude"] == "mce"


def test_committed_comparison_is_current():
    """examples/data/j2_amplitude/j2_amplitude.csv matches the models, revision and workbooks."""
    import importlib.util

    root = Path(__file__).resolve().parents[1]
    path = root / "examples" / "j2_amplitude_comparison.py"
    spec = importlib.util.spec_from_file_location("j2_amplitude_comparison", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main(["--check"]) == 0
