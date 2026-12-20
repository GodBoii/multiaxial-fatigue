"""Exact invariant reductions for closed convex polygonal load paths (decision d151/d152).

Verifies:
  - exact 5-D isometric J2 minimum enclosing ball (Welzl) on the Gates triangle and Kim diamond;
  - exact hydrostatic extrema and peak principal stress from vertices;
  - quadratic O(K^-2) convergence of CROSSLAND and SINES on inscribed K-gons to harmonic ellipses;
  - decision Q3: CROSSLAND and SINES with --j2-amplitude mce refuse polygons (Flag = 3);
  - end-to-end Paths-sheet workbook evaluation and Error_load round-trip.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import multifat.cli.run as runmod
from multifat.eval.endurance import damage, scaled_case
from multifat.imp.experimental_data import build_stress_tensor, stress_to_strain_iso
from multifat.models.errors import LoadingScopeError
from multifat.models.invariant_methods.polygon_invariants import (
    enclosing_ball,
    polygon_hydrostatic_extrema,
    polygon_peak_principal_stress,
    polygon_sqrt_j2_amplitude,
)
from multifat.models.invariant_methods.stress_invariants import sqrt_j2_amplitude
from multifat.models.registry import get_models
from multifat.report.export_csv import OUT_OF_SCOPE_FLAG

sys.path.insert(0, str(Path(__file__).parent))
from test_paths_import import PROP, TRI, _extrema, _path_workbook  # noqa: E402

pytestmark = pytest.mark.filterwarnings("ignore:.*does not match any overlay:RuntimeWarning")

E, NU = 72000.0, 0.33
PARAMS = {"E": E, "nu": NU, "Sy": 380.0, "Su": 480.0, "Sigm1": 160.0, "Taum1": 100.0}


def _polygon_case(verts):
    S = np.stack([build_stress_tensor(*v) for v in verts])
    Ep = np.stack([stress_to_strain_iso(t, E, NU) for t in S])
    zero = np.zeros((3, 3))
    return {"S0": zero, "E0": zero, "S1": zero, "E1": zero, "H": None, "path": {"S": S, "E": Ep}}


def _sampled_sinusoid(axial, shear, phase_deg, k_verts, *, mean_ax=0.0):
    phi = math.radians(phase_deg)
    thetas = np.linspace(0.0, 2.0 * math.pi, k_verts, endpoint=False)
    verts = [(0.0, mean_ax + axial * math.sin(th), shear * math.sin(th + phi)) for th in thetas]
    return _polygon_case(verts)


def _harmonic_case(axial, shear, phase_deg, *, mean_ax=0.0):
    phi = math.radians(phase_deg)
    s_mean = build_stress_tensor(0.0, mean_ax, 0.0)
    s_sin = build_stress_tensor(0.0, axial, shear * math.cos(phi))
    s_cos = build_stress_tensor(0.0, 0.0, shear * math.sin(phi))
    e_mean = stress_to_strain_iso(s_mean, E, NU)
    e_sin = stress_to_strain_iso(s_sin, E, NU)
    e_cos = stress_to_strain_iso(s_cos, E, NU)
    return {
        "S0": s_mean + s_sin,
        "S1": s_mean - s_sin,
        "E0": e_mean + e_sin,
        "E1": e_mean - e_sin,
        "H": {
            "S_mean": s_mean,
            "S_sin": s_sin,
            "S_cos": s_cos,
            "E_mean": e_mean,
            "E_sin": e_sin,
            "E_cos": e_cos,
        },
    }


def test_gates_triangle_and_kim_diamond_closed_forms():
    """Exact hydrostatic, peak principal stress, and 5-D sqrt(J2,a) on Gates and Kim polygons."""
    sa, ta = 200.0, 100.0
    gates = _polygon_case([(0, -sa, 0), (0, sa, ta), (0, sa, -ta)])
    S_g = gates["path"]["S"]
    h_a, h_m, h_max = polygon_hydrostatic_extrema(S_g)
    assert (h_a, h_m, h_max) == pytest.approx((sa / 3.0, 0.0, sa / 3.0), rel=1e-12)

    # In J2-isometric 2-D slice (x = sigma/sqrt(3), y = tau):
    # A = (-sa/sqrt(3), 0), B = (sa/sqrt(3), ta), C = (sa/sqrt(3), -ta)
    x0 = sa / math.sqrt(3.0)
    expected_j2_gates = ((2.0 * x0) ** 2 + ta**2) / (4.0 * x0)
    assert polygon_sqrt_j2_amplitude(S_g, "mcc") == pytest.approx(expected_j2_gates, rel=1e-12)
    assert polygon_peak_principal_stress(S_g) == pytest.approx(
        0.5 * sa + math.hypot(0.5 * sa, ta), rel=1e-12
    )

    # Kim 90-deg triangular diamond: (0, ta), (sa, 0), (0, -ta), (-sa, 0)
    kim = _polygon_case([(0, 0, ta), (0, sa, 0), (0, 0, -ta), (0, -sa, 0)])
    S_k = kim["path"]["S"]
    assert polygon_sqrt_j2_amplitude(S_k, "mcc") == pytest.approx(max(x0, ta), rel=1e-12)
    assert polygon_peak_principal_stress(S_k) == pytest.approx(max(sa, ta), rel=1e-12)


@pytest.mark.parametrize("name", ["CROSSLAND", "SINES"])
def test_inscribed_polygon_converges_quadratically_to_harmonic(name):
    """5-D Welzl enclosing ball converges as O(K^-2) to the exact harmonic MCC value."""
    model = get_models([name])[0]
    harm = _harmonic_case(axial=240.0, shear=130.0, phase_deg=75.0, mean_ax=40.0)
    ref = damage(model, PARAMS, harm, None)

    errors = []
    for k_verts in (16, 64, 256):
        poly = _sampled_sinusoid(
            axial=240.0, shear=130.0, phase_deg=75.0, k_verts=k_verts, mean_ax=40.0
        )
        val = damage(model, PARAMS, poly, None)
        errors.append(abs(val - ref) / abs(ref))

    assert errors[1] < errors[0] / 8.0 and errors[2] < errors[1] / 8.0
    assert errors[2] < 2e-4


def test_j2_polygon_converges_and_mce_refuses_polygons(tmp_path):
    """Decision Q3: --j2-amplitude mce has path_support == 'harmonic' and skips polygons."""
    harm = _harmonic_case(axial=220.0, shear=140.0, phase_deg=60.0)
    ref = sqrt_j2_amplitude(harm["H"]["S_sin"], harm["H"]["S_cos"], "mcc")
    poly = _sampled_sinusoid(axial=220.0, shear=140.0, phase_deg=60.0, k_verts=256)
    assert polygon_sqrt_j2_amplitude(poly["path"]["S"], "mcc") == pytest.approx(ref, rel=2e-4)

    with pytest.raises(LoadingScopeError):
        polygon_sqrt_j2_amplitude(poly["path"]["S"], "mce")

    for name in ("CROSSLAND", "SINES"):
        mdl = get_models([name])[0]
        assert mdl.path_support == "polygon"
        mdl.np_j2_rule = "mce"
        assert mdl.path_support == "harmonic"
        with pytest.raises(LoadingScopeError):
            damage(mdl, PARAMS, poly, None)

    # Through evaluate_model with j2_amplitude="mce": TRI becomes Flag = 3 (out_of_scope)
    rows = [("TRI", _extrema(TRI), 20000), ("PROP", _extrema(PROP), 30000)]
    _path_workbook(tmp_path, {"TRI": TRI, "PROP": PROP}, rows)
    data, material = runmod.load_material("23_Al2024_T3_Gates", data_folder=tmp_path)
    params = runmod.build_params(runmod.exp.get_material_properties(data, material=material))
    ev = runmod.evaluate_model(data, material, "CROSSLAND", params, None, j2_amplitude="mce")
    tri_cid = [
        c for c, b in data[material]["cases"].items() if b["meta"]["specimen_id"] == "PATH_TRI"
    ][0]
    assert tri_cid in {entry["id"] for entry in ev.out_of_scope}
    csv_path = runmod.write_variant(ev, "", tmp_path / "mce_out")
    df = pd.read_csv(csv_path)
    tri_row = df[df["Specimen_id"] == "PATH_TRI"].iloc[0]
    assert int(tri_row["Flag"]) == OUT_OF_SCOPE_FLAG


@pytest.mark.parametrize("model_name", ["CROSSLAND", "SINES"])
def test_polygon_workbook_evaluates_invariants_and_load_error(tmp_path, model_name):
    """End-to-end: CROSSLAND and SINES evaluate TRI and export consistent Error_load."""
    rows = [("TRI", _extrema(TRI), 20000), ("PROP", _extrema(PROP), 30000)]
    _path_workbook(tmp_path, {"TRI": TRI, "PROP": PROP}, rows)
    data, material = runmod.load_material("23_Al2024_T3_Gates", data_folder=tmp_path)
    params = runmod.build_params(runmod.exp.get_material_properties(data, material=material))

    ev = runmod.evaluate_model(data, material, model_name, params, None)
    assert ev.out_of_scope == []

    csv_path = runmod.write_variant(ev, "", tmp_path / f"out_{model_name}")
    df = pd.read_csv(csv_path)
    tri_row = df[df["Specimen_id"] == "PATH_TRI"].iloc[0]
    assert int(tri_row["Flag"]) == 1
    assert np.isfinite(tri_row["CP_value"]) and tri_row["CP_value"] > 0
    assert np.isfinite(tri_row["Error_load"])

    tri_cid = [
        c for c, b in data[material]["cases"].items() if b["meta"]["specimen_id"] == "PATH_TRI"
    ][0]
    tri_case = runmod._case_tensors(ev, tri_cid)
    model = get_models([model_name])[0]
    reached = damage(
        model, params, scaled_case(tri_case, math.exp(-float(tri_row["Error_load"]))), None
    )
    assert reached == pytest.approx(float(tri_row["DP_fit"]), rel=1e-9)


def test_enclosing_ball_edge_cases():
    """Sanity checks on single-point and collinear 5-D enclosing balls."""
    r0, c0 = enclosing_ball(np.array([[1.0, 2.0, 3.0]]))
    assert r0 == 0.0 and np.allclose(c0, [1.0, 2.0, 3.0])
    pts = np.array([[float(k), 0.0, 0.0, 0.0, 0.0] for k in (-2, -1, 0, 1, 3)])
    r1, c1 = enclosing_ball(pts)
    assert r1 == pytest.approx(2.5, rel=1e-12)
    assert np.allclose(c1, [0.5, 0.0, 0.0, 0.0, 0.0], atol=1e-12)
