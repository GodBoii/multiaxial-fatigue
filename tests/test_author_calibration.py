"""d140: plane constants by the procedures of the original papers (issue #14)."""

import math

import numpy as np
import pytest

from multifat.eval.author_calibration import (
    L_GRID,
    AuthorCalibrationUnavailable,
    findley_author,
    findley_k_from_limits,
    li_author,
    li_objective,
)


@pytest.mark.parametrize("r", [1.05, 1.3, 1.6, math.sqrt(3.0), 1.95])
def test_findley_k_makes_eqs_19_and_24_agree(r):
    """f from fully reversed torsion (Eq. 19) equals f from bending (Eq. 24) at the same life."""
    t, f_m1 = 250.0, 250.0 * r
    k = findley_k_from_limits(f_m1, t)
    assert k > 0.0
    assert t * math.sqrt(1 + k**2) == pytest.approx(f_m1 * (k + math.sqrt(1 + k**2)) / 2, rel=1e-12)


@pytest.mark.parametrize("r", [0.9, 1.0, 2.0, 2.5])
def test_findley_outside_its_domain_is_unavailable(r):
    with pytest.raises(AuthorCalibrationUnavailable, match="1 < f_-1/t_-1 < 2"):
        findley_k_from_limits(250.0 * r, 250.0)


def test_findley_needs_limits_at_the_same_life():
    sources = {"Sigm1": [{"reference_cycles": 1e7}], "Taum1": [{"reference_cycles": 2e6}]}
    with pytest.raises(AuthorCalibrationUnavailable, match="same life"):
        findley_author(sources, 400.0, 260.0)
    same = {"Sigm1": [{"reference_cycles": 2e6}], "Taum1": [{"reference_cycles": 2e6}]}
    record = findley_author(same, 400.0, 260.0)
    assert record["k_FI"] == pytest.approx(findley_k_from_limits(400.0, 260.0))
    assert record["input_role"] == "fitted_reference_strengths"
    assert "fitted reference strengths" in record["procedure"]
    assert record["limit_sources"]["Sigm1"][0]["reference_cycles"] == 2e6
    with pytest.raises(AuthorCalibrationUnavailable, match="both"):
        findley_author(same, 400.0, None)


def test_li_recovers_the_weight_of_synthetic_data():
    """Uniaxial tests generated on the torsion curve with L = 3.77 return L = 3.77 (Eq. 32)."""
    E, nu, tau_f, b0 = 200000.0, 0.3, 700.0, -0.09
    G = E / (2 * (1 + nu))
    lives = np.array([2e4, 8e4, 3e5, 1e6, 4e6])
    rhs = tau_f**2 / G * (2 * lives) ** (2 * b0)
    L_true = 3.77
    shear, normal = (1 + nu), L_true * (1 - nu) / 2  # Eq. (31): (ds de / 8)(shear + normal)
    q = rhs / (shear + normal)  # ds de / 8 of each test
    lhs0, lhs1 = q * shear, q * (shear + (1 - nu) / 2)
    record = li_author(lhs0, lhs1, lives, tau_f, b0, E, nu)
    assert record["L_LI"] == pytest.approx(L_true)
    assert record["P_F_min"] == pytest.approx(0.0, abs=1e-20)
    assert not record["at_bound"]
    assert L_GRID[0] == 0.0 and L_GRID[-1] == 10.0 and len(L_GRID) == 1001
    p = li_objective(L_GRID, lhs0, lhs1, lives, tau_f, b0, G)
    assert np.argmin(p) == 377


def test_li_at_the_grid_bound_is_flagged():
    E, nu, tau_f, b0 = 200000.0, 0.3, 700.0, -0.09
    lives = np.array([1e5, 1e6])
    G = E / (2 * (1 + nu))
    rhs = tau_f**2 / G * (2 * lives) ** (2 * b0)
    record = li_author(2 * rhs, 3 * rhs, lives, tau_f, b0, E, nu)  # already above at L = 0
    assert record["L_LI"] == 0.0 and record["at_bound"]


def test_pipeline_author_mode_records_the_procedures(tmp_path):
    """--calibration-mode author: k_FI from the R = -1 limits (no design tests), L_LI from Eq. 32,
    scatter values kept apart; production mode leaves the record unchanged."""
    import json
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).parent))
    from workbook_factory import write_workbook

    from multifat.cli.pipeline import run_workbook

    wb = write_workbook(tmp_path / "W.xlsx")
    run_workbook(wb, models=["FIN", "LI"], results_dir=tmp_path / "a", calibration_mode="author")
    run_workbook(wb, models=["FIN", "LI"], results_dir=tmp_path / "s")
    author = json.loads((tmp_path / "a" / "W_calibration.json").read_text("utf-8"))
    scatter = json.loads((tmp_path / "s" / "W_calibration.json").read_text("utf-8"))
    assert (author["calibration_mode"], scatter["calibration_mode"]) == ("author", "scatter")
    assert author["procedures"]["k_FI"]["kind"] == "author_procedure"
    assert scatter["procedures"]["k_FI"]["kind"] == "scatter_minimisation"
    assert author["params"]["k_FI"] == pytest.approx(findley_k_from_limits(420.0, 300.0))
    assert author["design_case_ids"]["k_FI"] == []
    assert author["scatter_alternative"]["k_FI"] == pytest.approx(scatter["params"]["k_FI"])
    assert author["params"]["L_LI"] in set(L_GRID.tolist())
    assert "Li et al. (2021)" in author["source"]["L_LI"]
