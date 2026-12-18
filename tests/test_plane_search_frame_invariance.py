"""The critical-plane value must not depend on the frame of the stress tensor (review, d125).

In a tube test a plane and its conjugate carry the same shear amplitude but different normal
stress, so the tie rule decides; before the conjugate pass the search found one or the other
depending on the orientation of the tensor (MDC up to 12 %).
"""

import numpy as np
import pytest

from multifat.models.errors import LoadingScopeError
from multifat.models.registry import get_models
from multifat.planes.sampling import build_R_list

R_LIST = build_R_list()

E, NU = 206000.0, 0.3
P = dict(
    E=E, nu=NU, Su=900.0, Sy=600.0, Sigm1=400.0, Taum1=250.0, k_MGSE=0.6, a_MSWT=0.3,
    sigma_f=1200.0, b_fat=-0.09, tau_f=700.0, b0=-0.08, epsilon_f=0.5, c_fat=-0.6,
    gamma_f=0.9, c0=-0.55,
)  # fmt: skip


def _t(ax=0.0, sh=0.0):
    t = np.zeros((3, 3))
    t[1, 1] = ax
    t[0, 1] = t[1, 0] = sh
    return t


def _strain(s):
    return ((1 + NU) * s - NU * np.trace(s) * np.eye(3)) / E


def _evaluate(model, mean, sin, cos):
    h = {
        "S_mean": mean, "S_sin": sin, "S_cos": cos,
        "E_mean": _strain(mean), "E_sin": _strain(sin), "E_cos": _strain(cos),
    }  # fmt: skip
    s0, s1 = mean + sin, mean - sin
    return model.evaluate_case(
        S0=s0, E0=_strain(s0), S1=s1, E1=_strain(s1), params=P, harmonics=h, R_list=R_LIST
    ).values[""]


def _rotation(rng):
    q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    return q * np.sign(np.linalg.det(q))


@pytest.mark.parametrize("name", ["MKBM", "ZHANGYAO", "MCD", "MWCM"])
def test_45_deg_out_of_phase_with_mean_shear_is_frame_invariant(name):
    (model,) = get_models([name])
    parts = (_t(sh=60.0), _t(ax=180.0, sh=80.0), _t(sh=80.0))
    ref = _evaluate(model, *parts)
    rng = np.random.default_rng(11)
    for _ in range(4):
        q = _rotation(rng)
        value = _evaluate(model, *(q @ p @ q.T for p in parts))
        assert value == pytest.approx(ref, rel=1e-4)


def test_mdc_45_deg_out_of_phase_is_frame_invariant_and_its_scope_too():
    """MDC is fully reversed only: without the mean shear the value is frame invariant, and
    with it the critical plane carries a mean normal stress in every frame (out of scope)."""
    (model,) = get_models(["MDC"])
    parts = (np.zeros((3, 3)), _t(ax=180.0, sh=80.0), _t(sh=80.0))
    ref = _evaluate(model, *parts)
    rng = np.random.default_rng(11)
    with_mean = (_t(sh=60.0),) + parts[1:]
    for _ in range(4):
        q = _rotation(rng)
        assert _evaluate(model, *(q @ p @ q.T for p in parts)) == pytest.approx(ref, rel=1e-4)
        with pytest.raises(LoadingScopeError):
            _evaluate(model, *(q @ p @ q.T for p in with_mean))
