"""Kanazawa, Miller & Brown (1979) rotation factor F, p. 224 and Eq. (10).

K. Kanazawa, K.J. Miller, M.W. Brown, Fatigue Fract. Eng. Mater. Struct. 2 (1979) 217-228,
doi:10.1111/j.1460-2695.1979.tb01357.x, checked against the PDF supplied by the maintainer.

The paper prints no F per test (Table 1 gives the strain and stress amplitudes only), so the
reproduction is the closed form Eq. (10) against the definition (shear strain range at 45 deg to
the maximum shear plane over the maximum range), evaluated by plane scan on sinusoidal
axial-torsion strain paths, and the two cases stated in the text: F = 0 in phase and F = 1 for
phi = 90 deg with lambda = 1 + nu.
"""

import numpy as np
import pytest

from multifat.history.np_factor import kanazawa_F_sinusoidal, kanazawa_rotation_factor

T = np.linspace(0.0, 1.0, 720, endpoint=False)


def tube(lam, phi, nu, eps_a=0.01):
    """eps = eps_a sin(wt), gamma = lam eps_a sin(wt - phi), transverse strains -nu eps."""
    eps = eps_a * np.sin(2 * np.pi * T)
    gam = lam * eps_a * np.sin(2 * np.pi * T - phi)
    E = np.zeros((T.size, 3, 3))
    E[:, 0, 0] = eps
    E[:, 1, 1] = E[:, 2, 2] = -nu * eps
    E[:, 0, 1] = E[:, 1, 0] = gam / 2.0
    return E


# lambda and phi of the tests of Table 1 (p. 219), plastic and elastic Poisson ratios
CASES = [
    (lam, phi, nu)
    for lam in (1.0, 1.5, 2.0, 4.0)
    for phi in (0, 30, 45, 90, 135, 180)
    for nu in (0.3, 0.5)
]


@pytest.mark.parametrize("lam, phi, nu", CASES)
def test_eq10_equals_the_definition(lam, phi, nu):
    F = kanazawa_rotation_factor(tube(lam, np.radians(phi), nu))
    # 720 samples underestimate a range by at most 1 - cos(pi/720) = 1e-5 of it
    assert F == pytest.approx(kanazawa_F_sinusoidal(lam, np.radians(phi), nu), abs=2e-5)


@pytest.mark.parametrize("nu", [0.3, 0.5])
def test_stated_limits(nu):
    for lam in (0.5, 1.0, 4.0):
        assert kanazawa_F_sinusoidal(lam, 0.0, nu) == pytest.approx(0.0, abs=1e-12)
        # plane-angle refinement leaves a residual of order 1e-8
        assert kanazawa_rotation_factor(tube(lam, 0.0, nu)) == pytest.approx(0.0, abs=1e-6)
    assert kanazawa_F_sinusoidal(1.0 + nu, np.pi / 2, nu) == pytest.approx(1.0)
    assert kanazawa_rotation_factor(tube(1.0 + nu, np.pi / 2, nu)) == pytest.approx(1.0, abs=1e-6)


def test_frame_and_surface_normal():
    """The factor does not depend on the frame once the surface normal is rotated with it."""
    E = tube(2.0, np.radians(60), 0.5)
    rng = np.random.default_rng(1)
    q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    rotated = np.einsum("ij,njk,lk->nil", q, E, q)
    F0 = kanazawa_rotation_factor(E)
    assert kanazawa_rotation_factor(rotated, surface_normal=q @ [0, 0, 1]) == pytest.approx(F0)
    assert kanazawa_rotation_factor(np.zeros((4, 3, 3))) == 0.0
