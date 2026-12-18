"""MGSE_YU: Yu, Zhu, Liu & Liu (2017) Materials 10:923, doi:10.3390/ma10080923, Eq. (11) p.4 and
Table 1 p.5 (PDF supplied by the maintainer, 2026-12-11).

Findings:
- Eq. (11) is implemented as printed; on elastic strains its torsion value is the elastic part of
  the life relation of Eq. (11), checked below with the Table 1 constants of TC4.
- The paper places the critical plane "close to the maximum shear strain plane" (p.4). Since d132
  the repository uses the maximum shear strain plane, ties towards the larger MGSE; MGSE_YU_ext
  keeps the maximum MGSE (the former rule, equal to GSE of Ince & Glinka 2014). The experimental
  lives are given only in figures.
"""

import numpy as np
import pytest
from _paper import bending_torsion, load_table

from multifat.eval.evaluator import best_cp_for_case
from multifat.models.cp_methods.mgse_yu import MGSE_Yu
from multifat.planes.sampling import build_R_list

YU = load_table("yu2017_table1").iloc[0]
PLANES = build_R_list()


def _best(method, params, sigma, tau, E, nu):
    """Plane search on R = -1 bending/torsion with elastic strains."""
    S = bending_torsion(sigma, tau)
    strain = ((1 + nu) * S - nu * np.trace(S) * np.eye(3)) / E
    return best_cp_for_case(
        S0=S, S1=-S, E0=strain, E1=-strain, R_list=PLANES, method=method, params=params
    )


@pytest.mark.parametrize("N", [1e4, 1e5, 1e6])
def test_mgse_yu_torsion_is_the_elastic_part_of_eq11(N):
    """Fully reversed torsion with tau_a = tau_f' (2N)^b0: MGSE = tau_f'^2/G (2N)^(2 b0)."""
    E, nu = YU.E_GPa * 1e3, YU.nu_e
    G = E / (2 * (1 + nu))  # elastic workbook strains: isotropic G
    tau_a = YU.tau_f * (2 * N) ** YU.b0
    best = _best(MGSE_Yu(), {"E": E, "nu": nu}, 0.0, tau_a, E, nu)
    assert best.by_metric == pytest.approx(YU.tau_f**2 / G * (2 * N) ** (2 * YU.b0), rel=1e-9)


def test_critical_plane_is_maximum_shear_strain_plane():
    """R = -1 tension: 45 deg plane, gamma_a = (1 + nu) eps_a, eps_n,a = (1 - nu)/2 eps_a (d132)."""
    E, nu, s_a = 200000.0, 0.3, 300.0
    eps = s_a / E
    best = _best(MGSE_Yu(), {"E": E, "nu": nu}, s_a, 0.0, E, nu)
    expected = (s_a / 2) * (1 + nu) * eps + (s_a / 2) * (1 - nu) / 2 * eps
    assert best.by_metric == pytest.approx(expected, rel=1e-9)
    # the maximum-MGSE plane (the former rule, MGSE_YU_ext) lies off 45 deg and gives more
    assert best.ext > best.by_metric * (1 + 1e-6)


def test_ext_is_the_maximum_mgse_as_gse():
    """MGSE_YU_ext keeps the maximum-damage plane: equal to GSE (Ince & Glinka 2014)."""
    from multifat.models.cp_methods.gse import GSE

    E, nu = 200000.0, 0.3
    for sigma, tau in ((300.0, 0.0), (200.0, 120.0), (0.0, 150.0)):
        yu = _best(MGSE_Yu(), {"E": E, "nu": nu}, sigma, tau, E, nu)
        gse = _best(GSE(), {"E": E, "nu": nu}, sigma, tau, E, nu)
        assert yu.ext == pytest.approx(gse.ext, rel=1e-9)
