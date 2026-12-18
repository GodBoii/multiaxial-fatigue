"""Path-grouped S-N interpolation for native-life load-equivalent error (issue #37)."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from multifat.eval.endurance import case_from_amplitudes, scaled_case
from multifat.eval.load_error import native_life_load_error
from multifat.eval.path_load_error import (
    evaluate_native_load_errors_by_path,
    group_cases_by_path,
    native_life_load_errors_by_path,
)
from multifat.models.base import CaseResult
from multifat.models.comparison import ComparisonCapabilities, capabilities_for_name
from multifat.models.errors import LoadingScopeError
from multifat.models.registry import get_models
from multifat.planes.sampling import build_R_list

E, NU = 206000.0, 0.3
R_LIST = build_R_list(n1=12, n2=24)


def _out_of_phase_case(axial: float, shear: float, phase_deg: float, *, E_val=E, nu_val=NU):
    """Harmonic axial + shear case with an arbitrary phase shift on torsion."""
    base = case_from_amplitudes(axial=axial, shear=0.0, E=E_val, nu=nu_val)
    phi = math.radians(phase_deg)
    s_sin = base["H"]["S_sin"].copy()
    s_cos = base["H"]["S_cos"].copy()
    s_sin[0, 1] = s_sin[1, 0] = shear * math.cos(phi)
    s_cos[0, 1] = s_cos[1, 0] = shear * math.sin(phi)
    from multifat.imp.experimental_data import stress_to_strain_iso

    e_sin = stress_to_strain_iso(s_sin, E_val, nu_val)
    e_cos = stress_to_strain_iso(s_cos, E_val, nu_val)
    return {
        "S0": s_sin,
        "S1": -s_sin,
        "E0": e_sin,
        "E1": -e_sin,
        "H": {
            "S_mean": base["H"]["S_mean"],
            "S_sin": s_sin,
            "S_cos": s_cos,
            "E_mean": base["H"]["E_mean"],
            "E_sin": e_sin,
            "E_cos": e_cos,
        },
        "meta": {},
    }


def test_group_cases_by_normalised_stress_and_strain_tensors():
    """Tests are grouped by normalised tensors (mean, ratio, phase, E/nu), never by labels."""
    # Path 1: proportional axial + shear (3 load levels, one with 1e-4 rounding perturbation)
    p1_a = case_from_amplitudes(axial=200.0, shear=100.0, E=E, nu=NU)
    p1_b = case_from_amplitudes(axial=300.0, shear=150.0, E=E, nu=NU)
    p1_c = case_from_amplitudes(axial=400.0, shear=200.05, E=E, nu=NU)
    # Path 2: same amplitudes as p1_a, but with a tensile mean stress
    p2 = case_from_amplitudes(axial=200.0, shear=100.0, mean=(0.0, 50.0, 0.0), E=E, nu=NU)
    # Path 3: 90 deg out-of-phase (2 load levels)
    p3_a = _out_of_phase_case(200.0, 100.0, 90.0)
    p3_b = _out_of_phase_case(300.0, 150.0, 90.0)
    # Path 4: same stress as p1_a, but different Young's modulus E -> separate strain ray
    p4 = case_from_amplitudes(axial=200.0, shear=100.0, E=70000.0, nu=0.33)

    groups = group_cases_by_path([p1_a, p2, p3_a, p1_b, p3_b, p1_c, p4])
    index_sets = sorted(tuple(g.indices) for g in groups)
    assert index_sets == [(0, 3, 5), (1,), (2, 4), (6,)]


def test_real_workbooks_group_into_expected_loading_paths():
    """Sanity check on real workbooks: 42CrMo4_Santus -> 3 paths, Al7075_T6 -> 9 paths."""
    from multifat.cli.run import load_material

    for mat, expected_paths in (("42CrMo4_Santus", 3), ("Al7075_T6", 9)):
        data, name = load_material(mat)
        cases = [
            {
                "S0": c[1][1]["stress"],
                "E0": c[1][1]["strain"],
                "S1": c[1][2]["stress"],
                "E1": c[1][2]["strain"],
                "H": c["harmonics"],
                "meta": c["meta"],
            }
            for c in data[name]["cases"].values()
        ]
        groups = group_cases_by_path(cases)
        assert len(groups) == expected_paths


class _CountingWrapper:
    """Counts evaluate_case calls while delegating to a real model."""

    def __init__(self, model):
        self._model = model
        self.calls = 0

    def __getattr__(self, name):
        return getattr(self._model, name)

    def evaluate_case(self, **kwargs):
        self.calls += 1
        return self._model.evaluate_case(**kwargs)


def test_morel_path_matches_direct_search_above_and_below_limit():
    """Path interpolation matches native_life_load_error within 0.2% on MOREL with far fewer calls."""
    from multifat.models.integral_methods.morel import Morel

    model = Morel()
    params = {"Sigm1": 420.0, "Taum1": 300.0}
    fit = {"p": 4.0e4, "q": 2.5e4, "r": 1.0e5}

    # 8 tests on 2 distinct paths, including loads below the Morel endurance limit (Nf_native = inf)
    base_ax = case_from_amplitudes(axial=450.0, shear=0.0, E=E, nu=NU)
    base_bi = case_from_amplitudes(axial=360.0, shear=170.0, E=E, nu=NU)
    cases = [
        scaled_case(base_ax, 0.85),  # below limit
        scaled_case(base_ax, 1.05),
        scaled_case(base_ax, 1.15),
        scaled_case(base_ax, 1.30),
        scaled_case(base_bi, 0.80),  # below limit
        scaled_case(base_bi, 1.05),
        scaled_case(base_bi, 1.20),
        scaled_case(base_bi, 1.35),
    ]
    lives = [2.0e6, 5.0e5, 1.5e5, 3.0e4, 1.5e6, 4.0e5, 1.0e5, 2.0e4]

    direct_counter = _CountingWrapper(model)
    direct = [
        native_life_load_error(direct_counter, params, c, None, fit, n)
        for c, n in zip(cases, lives)
    ]

    path_counter = _CountingWrapper(model)
    by_path, groups, curves = evaluate_native_load_errors_by_path(
        path_counter, params, cases, None, fit, lives
    )

    assert len(groups) == 2
    assert all(c is not None and math.isfinite(c.fatigue_limit_scale) for c in curves)
    assert np.all(np.isfinite(by_path))
    assert np.allclose(by_path, direct, atol=2e-3)
    assert path_counter.calls < direct_counter.calls


@pytest.mark.parametrize("model_name", ["MDC", "MMCCM", "LIUMAHADEVAN"])
def test_other_native_life_models_match_direct_search(model_name):
    """Path-grouped interpolation works generally across every native-life model (condition 4)."""
    model = get_models([model_name])[0]
    params = {
        "E": E,
        "nu": NU,
        "Sigm1": 420.0,
        "Taum1": 300.0,
        "Su": 950.0,
        "Sy": 800.0,
        "sigma_f": 1200.0,
        "epsilon_f": 0.4,
        "b_fat": -0.09,
        "c_fat": -0.6,
        "tau_f": 700.0,
        "gamma_f": 0.7,
        "b0": -0.085,
        "c0": -0.58,
    }
    base = case_from_amplitudes(axial=320.0, shear=160.0, E=E, nu=NU)
    cases = [scaled_case(base, s) for s in (0.85, 1.0, 1.15, 1.3)]
    lives = [1.0e6, 2.0e5, 5.0e4, 1.0e4]

    direct = [
        native_life_load_error(model, params, c, R_LIST, None, n) for c, n in zip(cases, lives)
    ]
    by_path = native_life_load_errors_by_path(model, params, cases, R_LIST, None, lives)
    assert np.all(np.isfinite(direct))
    assert np.allclose(by_path, direct, atol=2e-3)


def test_step_discontinuity_uses_tight_bracket_not_straight_line():
    """Curve with an abrupt step (inf -> 5 cycles at s=1.15) is bracketed accurately (condition 2)."""

    class _StepLifeModel:
        name = "STEP_NATIVE"

        def evaluate_case(self, *, S0, E0, S1, E1, params, R_list=None, harmonics=None):
            amp = float(np.asarray(harmonics["S_sin"])[1, 1])
            return CaseResult(values={"": amp}, aux={"amp": amp})

        def native_life(self, aux, params, fit=None):
            s = aux["amp"] / 200.0
            if s < 1.15:
                return float("inf")
            # Sharp drop from inf to 5 cycles at s = 1.15, then gentle decay
            return 5.0 * (1.15 / s) ** 6

    model = _StepLifeModel()
    base = case_from_amplitudes(axial=200.0, shear=0.0, E=E, nu=NU)
    cases = [scaled_case(base, s) for s in (0.95, 1.05, 1.25)]
    lives = [1.3e6, 1.4e5, 2.0]  # first two fall inside the (5, inf) step jump

    direct = [native_life_load_error(model, {}, c, None, None, n) for c, n in zip(cases, lives)]
    by_path, groups, curves = evaluate_native_load_errors_by_path(
        model, {}, cases, None, None, lives, load_tol=1e-3
    )

    assert len(groups) == 1
    assert curves[0] is not None
    # True threshold on representative (scale 1.05) is 1.15 / 1.05
    assert curves[0].fatigue_limit_scale == pytest.approx(1.15 / 1.05, rel=2e-3)
    assert np.allclose(by_path, direct, atol=1.5e-3)


def test_scope_edge_returns_nan_not_boundary():
    """An unreachable target behind a LoadingScopeError returns NaN, matching direct search."""

    class _ScopedNative:
        name = "SCOPED_NATIVE"

        def evaluate_case(self, *, S0, E0, S1, E1, params, R_list=None, harmonics=None):
            amp = float(np.asarray(harmonics["S_sin"])[1, 1])
            if amp > 300.0:
                raise LoadingScopeError("above 300 MPa")
            return CaseResult(values={"": amp}, aux={"amp": amp})

        def native_life(self, aux, params, fit=None):
            return (500.0 / aux["amp"]) ** 10

    model = _ScopedNative()
    base = case_from_amplitudes(axial=200.0, shear=0.0, E=E, nu=NU)
    cases = [scaled_case(base, 0.9), scaled_case(base, 1.1)]
    lives = [2.0**10, 1.0]  # second target requires amp = 500 > 300 (out of scope)

    by_path = native_life_load_errors_by_path(model, {}, cases, None, None, lives)
    # cases[0] has amp = 180 MPa; exact target life 2^10 needs amp = 250 MPa -> s* = 250 / 180
    assert by_path[0] == pytest.approx(-math.log(250.0 / 180.0), abs=2e-3)
    assert math.isnan(by_path[1])


def test_singleton_paths_delegate_to_direct_search():
    """A dataset with one test per path delegates directly to native_life_load_error."""
    from multifat.models.integral_methods.morel import Morel

    model = Morel()
    params = {"Sigm1": 420.0, "Taum1": 300.0}
    fit = {"p": 4.0e4, "q": 2.5e4, "r": 1.0e5}
    cases = [
        case_from_amplitudes(axial=480.0, shear=0.0, E=E, nu=NU),
        case_from_amplitudes(axial=0.0, shear=340.0, E=E, nu=NU),
    ]
    lives = [2.0e5, 3.0e5]

    by_path, groups, curves = evaluate_native_load_errors_by_path(
        model, params, cases, None, fit, lives
    )
    direct = [native_life_load_error(model, params, c, None, fit, n) for c, n in zip(cases, lives)]
    assert len(groups) == 2
    assert curves == [None, None]
    assert np.allclose(by_path, direct, atol=1e-12)


def test_capabilities_and_pipeline_load_error_method_option(tmp_path):
    """TVEIT2025 defaults to path load_error; pipeline --load-error-method path works for MOREL."""
    tveit_caps = capabilities_for_name("TVEIT2025")
    assert tveit_caps.load_error is True
    assert tveit_caps.load_error_method == "path"
    assert capabilities_for_name("MOREL").load_error_method == "direct"
    with pytest.raises(ValueError, match="load error method"):
        ComparisonCapabilities(load_error_method="invalid")

    from multifat.cli.pipeline import run_workbook
    from workbook_factory import write_workbook

    wb = write_workbook(tmp_path / "PathOpt.xlsx")
    run_workbook(wb, models=["MOREL"], results_dir=tmp_path / "direct", load_error_method="direct")
    run_workbook(wb, models=["MOREL"], results_dir=tmp_path / "path", load_error_method="path")

    df_d = pd.read_csv(tmp_path / "direct" / "MOREL_PathOpt.csv")
    df_p = pd.read_csv(tmp_path / "path" / "MOREL_PathOpt.csv")
    f_d = df_d[df_d.Flag != 2]["Error_load"].to_numpy(dtype=float)
    f_p = df_p[df_p.Flag != 2]["Error_load"].to_numpy(dtype=float)
    assert np.all(np.isfinite(f_d)) and np.all(np.isfinite(f_p))
    assert np.allclose(f_p, f_d, atol=2e-3)
