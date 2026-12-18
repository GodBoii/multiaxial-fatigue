"""Itoh et al. (1995) path measures: f_NP (Eq. 10) and Delta eps_I (Eq. 1).

T. Itoh, M. Sakane, M. Ohnami, D.F. Socie, J. Eng. Mater. Technol. 117 (1995) 285-292,
doi:10.1115/1.2804541, checked against the PDF supplied by the maintainer.

The 14 strain paths of Fig. 2 (p.286) are built in the gamma/sqrt(3)-eps plane with
Delta eps = Delta gamma/sqrt(3), traversed at constant speed (the tests are equivalent-strain
controlled). The tube strain tensor uses the plastic Poisson ratio 0.5: Table A1 prints
eps_I = 0.56 % at (eps, gamma/sqrt3) = (0.4, 0.4) %, which is 0.558 with nu = 0.5 and 0.573 with
nu = 0.3. Case 11 is read as two triangular waves 45 deg out of phase (the parallelogram of Fig. 2);
cases 6 and 7 as the staircases of Fig. A4(a), retraced.

Findings:
- Table 3: f_NP of all 14 paths to print precision; the circular path gives 0.9995 (printed
  constant 1.57 instead of pi/2);
- Table A1: eps_I, cos xi and |sin xi| eps_I of the 16 points of cases 6 and 10 to print precision;
- Table 2: Delta eps_I of every path at Delta eps = 0.50 % and of 6 paths at 0.80 %. At 0.80 % the
  printed 1.11 of cases 3-10 is 0.0065 below 2 x 0.558 = 1.117 %, which is the range implied by
  the paper's own Table A1 (eps_I = 0.56 % at both ends): strict xfails, read as a truncation.
"""

import numpy as np
import pytest
from _paper import load_table

from multifat.history.np_factor import ItohNPFactor, itoh_np_factor

NU_PLASTIC = 0.5
N_SAMPLES = 4000
A = 0.4  # half range in %, Delta eps = Delta gamma/sqrt(3) = 0.8 %

TABLE3 = load_table("itoh1995_tables2_3")
TABLEA1 = load_table("itoh1995_tableA1")


def tube(eps, gam_r3, nu=NU_PLASTIC):
    """Strain tensor history of a thin tube: axial eps, shear gamma = sqrt(3) gam_r3."""
    eps, gam = np.asarray(eps, float), np.sqrt(3.0) * np.asarray(gam_r3, float)
    E = np.zeros((eps.size, 3, 3))
    E[:, 0, 0] = eps
    E[:, 1, 1] = E[:, 2, 2] = -nu * eps
    E[:, 0, 1] = E[:, 1, 0] = gam / 2.0
    return E


def polyline(points, retrace=False, n=N_SAMPLES):
    """Constant-speed traversal of a closed polyline (retraced back when asked)."""
    P = np.asarray(points, float)
    if retrace:
        P = np.vstack([P, P[-2::-1]])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0.0, s[-1], n, endpoint=False)
    return np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])


def triangular(t):
    """Unit triangular wave, peak at t = 0, period 1."""
    return 4.0 * np.abs(((t + 0.25) % 1.0) - 0.5) - 1.0


def fig2_path(case, a=A):
    """Strain path of Fig. 2 (eps, gamma/sqrt3) for a half range a."""
    s = a / 0.4
    if case == 0:
        return polyline([(a, 0), (-a, 0), (a, 0)])
    if case == 1:
        return polyline([(0, 0), (a, 0), (-a, 0), (0, 0), (0, a), (0, -a), (0, 0)])
    if case == 2:
        pts = [(0, 0), (a, 0), (0, 0), (0, -a), (0, 0), (-a, 0), (0, 0), (0, a), (0, 0)]
        return polyline(pts)
    if case == 3:
        return polyline([(0, 0), (a, a), (-a, -a), (0, 0), (-a, a), (a, -a), (0, 0)])
    if case == 4:
        pts = [(0, 0), (a, a), (0, 0), (-a, a), (0, 0), (-a, -a), (0, 0), (a, -a), (0, 0)]
        return polyline(pts)
    if case == 5:
        return polyline([(a, a), (-a, -a), (a, a)])
    if case == 6:
        steps = [(0.4, 0.4), (0.3, 0.4), (0.3, 0.2), (0.1, 0.2), (0.1, 0.0), (-0.1, 0.0)]
        steps += [(-0.1, -0.2), (-0.3, -0.2), (-0.3, -0.4), (-0.4, -0.4)]
        return polyline([(s * x, s * y) for x, y in steps], retrace=True)
    if case == 7:
        steps = [(0.4, 0.4), (0.2, 0.4), (0.2, 0.0), (-0.2, 0.0), (-0.2, -0.4), (-0.4, -0.4)]
        return polyline([(s * x, s * y) for x, y in steps], retrace=True)
    if case == 8:
        return polyline([(a, a), (-a, a), (-a, -a)], retrace=True)
    if case == 9:
        return polyline([(-a, a), (a, a), (a, -a)], retrace=True)
    if case == 10:
        return polyline([(a, a), (-a, a), (-a, -a), (a, -a), (a, a)])
    if case == 11:
        t = np.linspace(0.0, 1.0, 2 * N_SAMPLES, endpoint=False)
        return a * triangular(t), a * triangular(t - 0.125)
    if case == 12:
        return polyline([(a, 0), (0, a), (-a, 0), (0, -a), (a, 0)])
    if case == 13:
        loop = [(a, 0), (0, a), (-a, 0), (0, -a), (a, 0)]
        return polyline(loop + loop[-2::-1])
    raise ValueError(case)


@pytest.mark.parametrize("case", TABLE3["case"].tolist())
def test_table3_f_np(case):
    printed = TABLE3.set_index("case").loc[case, "f_NP"]
    assert itoh_np_factor(tube(*fig2_path(case))).f_np == pytest.approx(printed, abs=0.005)


def _table2_rows():
    rows = []
    for case, d050, d080 in TABLE3[["case", "dEI_050", "dEI_080"]].itertuples(index=False):
        rows.append(pytest.param(case, 0.25, d050, id=f"case{case}-0.50"))
        marks = []
        if d080 == 1.11:
            reason = "Table 2 prints 1.11 %; Table A1 (eps_I = 0.56 % at both ends) gives 1.117 %"
            marks = [pytest.mark.xfail(strict=True, reason=reason)]
        rows.append(pytest.param(case, 0.40, d080, id=f"case{case}-0.80", marks=marks))
    return rows


@pytest.mark.parametrize("case, a, printed", _table2_rows())
def test_table2_principal_strain_range(case, a, printed):
    assert itoh_np_factor(tube(*fig2_path(case, a))).delta_eps_I == pytest.approx(
        printed, abs=0.005
    )


@pytest.mark.parametrize("case", [6, 10])
def test_tableA1_points(case):
    """eps_I, cos xi and |sin xi| eps_I at the points of Table A1, with A at point a."""
    rows = TABLEA1[TABLEA1["case"] == case]
    E = tube(rows["eps_pct"].to_numpy(), rows["gam_pct"].to_numpy())
    w, v = np.linalg.eigh(E)
    use_hi = np.abs(w[:, 2]) >= np.abs(w[:, 0])
    d = np.where(use_hi, w[:, 2], w[:, 0])
    n = np.where(use_hi[:, None], v[:, :, 2], v[:, :, 0])
    c = np.clip(np.abs(n @ n[0]), 0.0, 1.0)
    cos_xi = np.sign(d[0]) * np.sign(d) * (2 * c * c - 1)
    sin_eps = 2 * c * np.sqrt(1 - c * c) * np.abs(d)
    np.testing.assert_allclose(np.abs(d), rows["eps_I"], atol=0.005)
    np.testing.assert_allclose(cos_xi, rows["cos_xi"], atol=0.005)
    np.testing.assert_allclose(sin_eps, rows["sin_eps_I"], atol=0.005)
    # point a is the instant A of the whole path in the function as well
    full = itoh_np_factor(tube(*fig2_path(case)))
    assert full.eps_I_max == pytest.approx(rows["eps_I"].iloc[0], abs=0.005)


def test_circular_path_normalisation():
    """90 deg out-of-phase (circle in the gamma/sqrt3-eps plane): f_NP = 1.57/(pi/2) x ~1."""
    t = np.linspace(0.0, 1.0, N_SAMPLES, endpoint=False)
    res = itoh_np_factor(tube(A * np.cos(2 * np.pi * t), A * np.sin(2 * np.pi * t)))
    assert res.f_np == pytest.approx(1.0, abs=0.002)


def test_proportional_paths_are_zero_whatever_the_ratio_and_mean():
    t = np.linspace(0.0, 1.0, 360, endpoint=False)
    for ratio in (0.0, 0.3, 1.0, 5.0):
        for mean in (0.0, 0.2):
            lam = mean + np.sin(2 * np.pi * t)
            # eigenvector noise near the zero crossings of lam (weight eps_I -> 0)
            assert itoh_np_factor(tube(lam, ratio * lam)).f_np == pytest.approx(0.0, abs=1e-6)


def test_invariance_under_scaling_and_rotation():
    eps, gam = fig2_path(11)
    E = tube(eps, gam)
    base = itoh_np_factor(E)
    rng = np.random.default_rng(0)
    q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    rotated = itoh_np_factor(np.einsum("ij,njk,lk->nil", q, E, q))
    scaled = itoh_np_factor(3.0 * E)
    assert rotated.f_np == pytest.approx(base.f_np, abs=1e-9)
    assert rotated.delta_eps_I == pytest.approx(base.delta_eps_I, abs=1e-9)
    assert scaled.f_np == pytest.approx(base.f_np, abs=1e-12)
    assert scaled.delta_eps_I == pytest.approx(3.0 * base.delta_eps_I, abs=1e-12)


def test_zero_history_and_bad_shape():
    assert itoh_np_factor(np.zeros((4, 3, 3))) == ItohNPFactor(0.0, 0.0, 0.0, 0)
    with pytest.raises(ValueError):
        itoh_np_factor(np.zeros((4, 3)))
