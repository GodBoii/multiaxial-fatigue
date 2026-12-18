"""MGSE_ZHU: Zhu, Yu, Correia, De Jesus & Berto (2018) Int J Fatigue 112:279-288,
doi:10.1016/j.ijfatigue.2018.03.028; Eqs. (7)-(12) p.281, Tables 1 and 3 pp.282-284.

Findings (maintainer decision d131):
- Eq. (12) follows from Eqs. (7)-(11) with the normal strain amplitude on the maximum shear
  strain plane set to the axial strain amplitude (Eq. 8); the plane carries (1 - nu)/2 of it.
  The repository keeps Eq. (12) as printed and evaluates the real plane strain.
- Table 3 is not the mean of Eq. (12) over 5e3-5e4 cycles (Section 4.1 says the values were found
  "through some trials and errors"): TC4 gives 0.35 against 0.84. Strict xfail below.
The plastic Poisson ratio nu_p is not given in the paper; 0.5 is used.
"""

import numpy as np
import pytest
from _paper import bending_torsion, load_table

from multifat.eval.evaluator import best_cp_for_case
from multifat.eval.material_fits import zhu_k_mgse
from multifat.models.cp_methods.mgse_zhu import MGSE_Zhu
from multifat.planes.sampling import build_R_list

TABLE = load_table("zhu2018_tables1_3")
NU_P = 0.5


def eq12(N, r, *, elastic_only=False):
    """k_MGSE(N) of Eq. (12), with the constants of Table 1 (MPa)."""
    E, G, n = r.E_GPa * 1e3, r.G_GPa * 1e3, 2.0 * np.asarray(N, float)
    plastic = 0.0 if elastic_only else 1.0
    shear = r.tau_f**2 / G * n ** (2 * r.b0) + plastic * r.tau_f * r.gamma_f * n ** (r.b0 + r.c0)
    axial = (1 + r.nu_e) * r.sigma_f**2 / E * n ** (2 * r.b) + plastic * (
        1 + NU_P
    ) * r.sigma_f * r.epsilon_f * n ** (r.b + r.c)
    normal = r.sigma_f**2 / E * n ** (2 * r.b) + plastic * r.sigma_f * r.epsilon_f * n ** (
        r.b + r.c
    )
    return (shear - 0.5 * axial) / (0.5 * normal)


@pytest.mark.parametrize("r", list(TABLE.itertuples()), ids=lambda r: r.material)
def test_repository_k_is_the_elastic_part_of_eq12(r):
    """``zhu_k_mgse`` (repository elastic-strain convention) is Eq. (12) without plastic terms,
    with G = E / (2 (1 + nu)) instead of the tabulated G."""
    E = r.E_GPa * 1e3
    N = np.logspace(4, np.log10(2e6), 200)
    r_iso = r._replace(G_GPa=E / (2 * (1 + r.nu_e)) / 1e3)
    expected = float(np.mean(eq12(N, r_iso, elastic_only=True)))
    assert zhu_k_mgse(r.sigma_f, r.b, r.tau_f, r.b0, E, r.nu_e) == pytest.approx(
        expected, rel=1e-12
    )


@pytest.mark.xfail(
    strict=True,
    reason="Table 3 k_MGSE is not the mean of Eq. (12) over 5e3-5e4 cycles (paper: 'trials and "
    "errors'); TC4 0.35 vs 0.84, GH4169 0.37 vs 0.583, Ti-6Al-4V 0.61 vs 0.64",
)
def test_table3_is_mean_of_eq12_over_5e3_5e4():
    N = np.logspace(np.log10(5e3), np.log10(5e4), 400)
    for r in TABLE.itertuples():
        assert float(np.mean(eq12(N, r))) == pytest.approx(r.k_MGSE_table3, rel=0.05)


E, NU, K = 200000.0, 0.3, 0.6
P = {"E": E, "nu": NU, "k_MGSE": K}


def _best(sigma, tau):
    S = bending_torsion(sigma, tau)
    strain = ((1 + NU) * S - NU * np.trace(S) * np.eye(3)) / E
    return best_cp_for_case(
        S0=S, S1=-S, E0=strain, E1=-strain, R_list=build_R_list(), method=MGSE_Zhu(), params=P
    )


def test_critical_plane_is_maximum_shear_strain_plane():
    """R = -1 tension: 45 deg plane, gamma_a = (1 + nu) eps_a, eps_n,a = (1 - nu)/2 eps_a."""
    s = 300.0
    eps = s / E
    expected = (s / 2) * (1 + NU) * eps + K * (s / 2) * (1 - NU) / 2 * eps
    best = _best(s, 0.0)
    assert best.by_metric == pytest.approx(expected, rel=1e-9)
    # The maximum-MGSE plane (the former rule) lies off 45 deg and gives more.
    assert best.ext > best.by_metric * (1 + 1e-6)


def test_torsion_on_shear_plane():
    t = 200.0
    best = _best(0.0, t)
    assert best.by_metric == pytest.approx(t * t * 2 * (1 + NU) / E, rel=1e-9)
