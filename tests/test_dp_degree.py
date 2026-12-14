"""d136: the life-suppression threshold acts on the stress-equivalent slope dp_degree * k.

``dp_degree`` is the degree of a model's DP in the stress amplitude on its design loading
(R = -1 uniaxial tension, where the master curve is fitted). It is checked here against the
degree measured on that loading, log2 DP(2 s) / DP(s), for every enabled model the probe runs.
"""

import warnings

import numpy as np
import pytest

from multifat.cli.run import K_SLOPE_MAX, dp_degree_of, life_mode, metric_mode
from multifat.models.registry import get_models, model_names
from multifat.planes.sampling import build_R_list

R = build_R_list()
Z = np.zeros((3, 3))
PARAMS = dict(
    E=200000.0, nu=0.3, Sigm1=400.0, Taum1=250.0, Su=900.0, Sy=700.0, Tu=600.0, Sig0=600.0,
    Tau0=400.0, k_FS=0.5, k_FI=0.3, L_LI=0.5, k_MGSE=1.0, a_MSWT=0.5, k_PDS=0.3, b_fat=-0.09,
    sigma_f=1200.0, tau_f=800.0, b0=-0.1, m_sigma=11.0,
)  # fmt: skip
# DP not a power of the stress on the design loading (a mixed polynomial or a mean-stress term
# that does not scale): they keep the default degree 1, measured degree in the comment
MIXED = {
    "GOLOS": "quadratic + linear terms of Eq. (32) (1.54)",
    "KHALIJ": "quadratic + linear I_1,a term of Eq. (23) (1.67)",
    "MDC": "mean-stress fit of Eqs. (7)-(8) (1.11)",
    "ZHANGYAO": "C_a N* cross term of Eq. (6) (0.63)",
    "PI": "invariant amplitude with a hydrostatic term (0.84)",
    "VHN": "invariant amplitude with a hydrostatic term (0.84)",
}


def _uniaxial_dp(model, s):
    S = np.diag([0.0, s, 0.0])
    E = np.diag([-0.3 * s, s, -0.3 * s]) / PARAMS["E"]
    harmonics = dict(S_mean=Z, S_sin=S, S_cos=Z, E_mean=Z, E_sin=E, E_cos=Z)
    result = model.evaluate_case(
        S0=S, E0=E, S1=-S, E1=-E, params=PARAMS, R_list=R, harmonics=harmonics
    )
    return result.values[""]


def _measured_degrees():
    out = {}
    for name in model_names():
        try:
            (model,) = get_models([name])
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                low, high = _uniaxial_dp(model, 100.0), _uniaxial_dp(model, 200.0)
        except Exception:  # disabled, or constants the probe does not supply
            continue
        out[name] = (model, float(np.log2(high / low)))
    return out


def test_declared_degree_matches_the_design_loading():
    measured = _measured_degrees()
    assert len(measured) >= 45
    for name, (model, degree) in measured.items():
        declared = dp_degree_of(model)
        if name in MIXED:
            assert declared == 1, name
            assert abs(degree - round(degree)) > 0.1, f"{name} is homogeneous after all: {degree}"
            continue
        assert degree == pytest.approx(declared, abs=0.1), f"{name}: measured {degree:.3f}"
    energy = {n for n, (m, _) in measured.items() if dp_degree_of(m) == 2}
    assert {"SWT", "GSE", "MSWT", "LI", "SWTD", "EK"} <= energy
    assert dp_degree_of(measured["PDS_SWT"][0]) == 4


def test_threshold_on_the_stress_equivalent_slope():
    b = -1.0 / 10.0  # k = 10
    assert metric_mode(b) == ("Nf", pytest.approx(10.0))
    assert metric_mode(b, 2) == ("DP_DIFF", pytest.approx(10.0))  # k_sigma = 20 > 15
    assert metric_mode(-1.0 / 7.0, 2)[0] == "Nf"  # k_sigma = 14
    assert metric_mode(-1.0 / (K_SLOPE_MAX + 1))[0] == "DP_DIFF"
    curve = {"b": b, "sn_model": "basquin"}
    assert life_mode(curve, 2)[0] == "DP_DIFF" and life_mode(curve)[0] == "Nf"
