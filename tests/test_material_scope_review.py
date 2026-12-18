"""Material validity ranges added by the December 2026 scientific review (decision d125)."""

import numpy as np
import pytest

from multifat.models.errors import LoadingScopeError, MaterialScopeError
from multifat.models.registry import get_models

ROOT3 = np.sqrt(3.0)


def _case(axial=0.0, shear=0.0, mean_axial=0.0):
    z = np.zeros((3, 3))
    m, s = z.copy(), z.copy()
    m[1, 1] = mean_axial
    s[1, 1] = axial
    s[0, 1] = s[1, 0] = shear
    return {"S_mean": m, "S_sin": s, "S_cos": z.copy()}


def _run(name, params, h):
    (model,) = get_models([name])
    return model.evaluate_case(S0=None, E0=None, S1=None, E1=None, params=params, harmonics=h)


HYDRO = ["CROSSLAND", "VHN", "PI", "PBP", "GAM", "KAKUNO"]


@pytest.mark.parametrize("name", HYDRO)
def test_negative_hydrostatic_weight_is_out_of_scope(name):
    """t_-1/f_-1 < 1/sqrt(3) (AISI316L: 144/272) makes kappa < 0: the model is skipped."""
    params = {"Sigm1": 272.0, "Taum1": 144.0, "Su": 585.0, "Sig0": 400.0}
    with pytest.raises(MaterialScopeError):
        _run(name, params, _case(axial=100.0))


@pytest.mark.parametrize("name", HYDRO)
def test_ordinary_steel_still_runs_and_a_tensile_mean_raises_damage(name):
    params = {"Sigm1": 400.0, "Taum1": 260.0, "Su": 900.0, "Sig0": 600.0}
    lo = _run(name, params, _case(axial=200.0)).values[""]
    hi = _run(name, params, _case(axial=200.0, mean_axial=150.0)).values[""]
    assert hi > lo


def test_caim_needs_f_above_t():
    with pytest.raises(MaterialScopeError):
        _run("CAIM", {"Sigm1": 156.0, "Taum1": 175.0, "Su": 600.0}, _case(shear=175.0))


def test_pbp_beyond_the_zero_of_its_reference_line_is_out_of_loading_scope():
    # t_-1 > f_-1/sqrt(3): sqrt(J2A,rho) = t + rho (f/sqrt(3) - t) reaches 0 at a large mean
    params = {"Sigm1": 156.0, "Taum1": 175.0}
    with pytest.raises(LoadingScopeError):
        _run("PBP", params, _case(axial=78.0, mean_axial=156.0))
