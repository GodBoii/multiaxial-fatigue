"""MSWT: Zhu, Yu, Correia, De Jesus & Berto (2018) Int J Fatigue 112:279-288,
doi:10.1016/j.ijfatigue.2018.03.028; Eqs. (13) and (15) p.281, Tables 1 and 3 pp.282-284.

Findings:
- Eq. (15) is Eq. (13) on the plane normal to the axis of a fully reversed axial test, with the
  Coffin-Manson strain and Basquin stress; the repository evaluates Eq. (13) on every plane.
- Section 4.1 (pp.283-284) determines a by "making the two curves of tension-compression and torsion
  in the form of FP-Nf as close together as possible". With the Table 1 curves over 1e2-1e6
  cycles this reproduces a for wrought Ti-6Al-4V (0.318 against 0.32), not for TC4 (0.30 against
  0.35) or GH4169 (0.35 against 0.38): the paper does not say which data or life range it used.
"""

import numpy as np
import pytest
from _paper import load_table

from multifat.models.cp_methods.mswt import MSWT

TABLE = load_table("zhu2018_tables1_3")
ROWS = {r.material: r for r in TABLE.itertuples()}


def eq15(N, r, a):
    """DP_MSWT(N) of Eq. (15) with the constants of Table 1 (MPa)."""
    E, n = r.E_GPa * 1e3, 2.0 * np.asarray(N, float)
    return 4 * a * r.sigma_f**2 / E * n ** (2 * r.b) + 4 * a * r.sigma_f * r.epsilon_f * n ** (
        r.b + r.c
    )


def torsion_dp(N, r, a):
    """Eq. (13) in fully reversed torsion with the shear Coffin-Manson curve of Table 1.

    The shear plane gives (1 - a)/2 * (2 gamma_a)(2 tau_a); the 45 deg plane gives
    2a * (2 gamma_a/2) * tau_a. The larger one is the critical plane.
    """
    G, n = r.G_GPa * 1e3, 2.0 * np.asarray(N, float)
    tau_a = r.tau_f * n**r.b0
    gamma_a = r.tau_f / G * n**r.b0 + r.gamma_f * n**r.c0
    return 2.0 * max(a, 1.0 - a) * tau_a * gamma_a


def closest_a(r, lo=1e2, hi=1e6):
    """a that brings the Eq. (15) tension curve and the torsion curve closest (log RMS)."""
    N = np.logspace(np.log10(lo), np.log10(hi), 200)
    grid = np.linspace(0.01, 0.99, 981)
    cost = [np.mean(np.log(eq15(N, r, a) / torsion_dp(N, r, a)) ** 2) for a in grid]
    return float(grid[int(np.argmin(cost))])


def _axial_plane_tensors(s_a, e_a, nu):
    """Load-step tensors on the plane normal to the axis (local z = load axis)."""
    S = np.diag([0.0, 0.0, s_a])
    E = np.diag([-nu * e_a, -nu * e_a, e_a])
    return S, E, -S, -E


@pytest.mark.parametrize("r", list(TABLE.itertuples()), ids=lambda r: r.material)
@pytest.mark.parametrize("N", [1e3, 1e4, 1e5])
def test_eq13_on_the_axial_plane_is_eq15(r, N):
    """Eq. (13) of the repository, on the plane normal to the axis, equals Eq. (15)."""
    n = 2.0 * N
    s_a = r.sigma_f * n**r.b
    e_a = r.sigma_f / (r.E_GPa * 1e3) * n**r.b + r.epsilon_f * n**r.c
    S0, E0, S1, E1 = _axial_plane_tensors(s_a, e_a, r.nu_e)
    a = r.a_MSWT_table3
    dp = MSWT().evaluate_on_plane(S0r=S0, E0r=E0, S1r=S1, E1r=E1, params={"a_MSWT": a}).damage
    assert dp == pytest.approx(float(eq15(N, r, a)), rel=1e-12)


def test_a_equal_one_is_four_times_swt():
    """Eq. (13) with a = 1 is the SWT product sigma_max * eps_a, times 4 (Zhu p.281)."""
    s_a, e_a = 300.0, 300.0 / 200000.0
    S0, E0, S1, E1 = _axial_plane_tensors(s_a, e_a, 0.3)
    dp = MSWT().evaluate_on_plane(S0r=S0, E0r=E0, S1r=S1, E1r=E1, params={"a_MSWT": 1.0}).damage
    assert dp == pytest.approx(4.0 * s_a * e_a, rel=1e-12)


def test_table3_a_of_wrought_ti6al4v_from_the_table1_curves():
    """Section 4.1 rule on the Table 1 curves reproduces a = 0.32 (two decimals in Table 3)."""
    r = ROWS["Wrought Ti-6Al-4V"]
    assert abs(closest_a(r) - r.a_MSWT_table3) <= 0.005


@pytest.mark.xfail(
    strict=True,
    reason="Table 3 a for TC4 (0.35) and GH4169 (0.38) is not reproduced from the Table 1 curves "
    "(0.30 and 0.35 over 1e2-1e6 cycles); the paper does not give the data or the life range it "
    "used for Section 4.1",
)
@pytest.mark.parametrize("material", ["TC4", "GH4169"])
def test_table3_a_from_the_table1_curves(material):
    r = ROWS[material]
    assert abs(closest_a(r) - r.a_MSWT_table3) <= 0.005
