"""Harmonic stress-path processing of Papuga, Cízová & Karolczuk (2021) and Cízová (2021).

J. Papuga, E. Cízová, A. Karolczuk, Materials 14 (2021) 206, doi:10.3390/ma14010206, Eqs. (7)-(24)
(shear stress path on a plane) and (39)-(57), (77)-(81) (deviatoric path); E. Cízová, master thesis,
CTU Prague (2021), Eqs. (2.1), (2.5)-(2.6), (2.9)-(2.10), (3.26)-(3.30), (3.54)-(3.56), (3.65)-(3.68),
checked against the PDFs supplied by the maintainer.

Loading of Eq. (2): sigma_x, tau_xt, sigma_t, sigma_r, each c_a sin(2 pi t / P - delta_c) + c_m with
delta_x = 0, in the tube frame (x axial, t hoop, r radial). The shear path on any plane and the
deviatoric path are ellipses; MCC takes the major semi-axis and MCE sqrt(a^2 + b^2).

Findings:
- Eqs. (11)-(20) and (40)-(54) agree with the direct projection of the sampled tensor history;
- the repository's mcc_harmonic / mce_harmonic equal Eqs. (23) / (24), and sqrt_j2_amplitude (the
  hypersphere of Papadopoulos et al. 1997) equals the MCC amplitude of Eq. (56);
- Eq. (81): with MCE, sqrt(J2,a) of axial-torsion loading does not depend on the phase shift.
"""

import numpy as np
import pytest

from multifat.models.invariant_methods.stress_invariants import sqrt_j2_amplitude
from multifat.models.utils.shear_amplitude import shear_amplitude

N_T = 2048
T = np.arange(N_T) * (2.0 * np.pi / N_T)


def random_loads(rng, n):
    """Amplitudes, means (MPa) and phases (rad) of sigma_x, tau_xt, sigma_t, sigma_r."""
    out = []
    for _ in range(n):
        amp = rng.uniform(0.0, 300.0, 4)
        mean = rng.uniform(-150.0, 150.0, 4)
        delta = np.r_[0.0, rng.uniform(0.0, 2.0 * np.pi, 3)]
        out.append((amp, mean, delta))
    return out


LOADS = random_loads(np.random.default_rng(2021), 12)


def tensor_parts(amp, mean, delta):
    """M, S_sin, S_cos with Sigma(t) = M + S_sin sin(wt) + S_cos cos(wt) (tube frame x, t, r)."""
    (sx, tx, st, sr), (dx, dt_, dtt, dr) = amp, delta
    sx_m, tx_m, st_m, sr_m = mean
    # c_a sin(wt - d) = c_a cos d sin(wt) - c_a sin d cos(wt); order (x, tau_xt, t, r)
    c = [sx * np.cos(dx), tx * np.cos(dt_), st * np.cos(dtt), sr * np.cos(dr)]
    s = [-sx * np.sin(dx), -tx * np.sin(dt_), -st * np.sin(dtt), -sr * np.sin(dr)]

    def build(x, txt, t, r):
        return np.array([[x, txt, 0.0], [txt, t, 0.0], [0.0, 0.0, r]])

    return build(sx_m, tx_m, st_m, sr_m), build(*c), build(*s)


def assert_sampled_radius(radius, a):
    """The largest sampled distance from the centre lies in [a cos(dt/2), a]: on an ellipse with
    major semi-axis a, the sample nearest to the vertex is within dt/2 of it in phase."""
    assert a * np.cos(np.pi / N_T) - 1e-9 <= radius <= a + 1e-9


def history(M, S_sin, S_cos):
    return M + np.sin(T)[:, None, None] * S_sin + np.cos(T)[:, None, None] * S_cos


def plane_vectors(theta, phi):
    """Eqs. (7)-(8) and the normal n = l x k."""
    l = np.array([-np.sin(phi), np.cos(phi), 0.0])
    k = np.array([-np.cos(theta) * np.cos(phi), -np.cos(theta) * np.sin(phi), np.sin(theta)])
    return l, k, np.cross(l, k)


def fgpq(amp, mean, delta, theta, phi):
    """Eqs. (15)-(20): harmonic coefficients and centre of the shear path on a plane."""
    (sx, tx, st, sr), (_, dtau, dt_, dr) = amp, delta
    sx_m, tx_m, st_m, sr_m = mean
    s2p, c2p, s2t = np.sin(2 * phi), np.cos(2 * phi), np.sin(2 * theta)
    st_ = np.sin(theta)
    f = (-0.5 * sx * s2p + tx * np.cos(dtau) * c2p + 0.5 * st * np.cos(dt_) * s2p) * st_
    g = (-tx * np.sin(dtau) * c2p - 0.5 * st * np.sin(dt_) * s2p) * st_
    p = (
        -0.5
        * (
            sx * np.cos(phi) ** 2
            + tx * np.cos(dtau) * s2p
            + st * np.cos(dt_) * np.sin(phi) ** 2
            - sr * np.cos(dr)
        )
        * s2t
    )
    q = (
        0.5
        * (tx * np.sin(dtau) * s2p + st * np.sin(dt_) * np.sin(phi) ** 2 - sr * np.sin(dr))
        * s2t
    )
    cl_m = (-0.5 * sx_m * s2p + tx_m * c2p + 0.5 * st_m * s2p) * st_
    ck_m = -0.5 * (sx_m * np.cos(phi) ** 2 + tx_m * s2p + st_m * np.sin(phi) ** 2 - sr_m) * s2t
    return f, g, p, q, cl_m, ck_m


def eq22_semi_axes(f, g, p, q):
    h = 0.5 * (f * f + g * g + p * p + q * q)
    root = np.sqrt(max(0.0, h * h - (f * q - g * p) ** 2))
    return np.sqrt(h + root), np.sqrt(max(0.0, h - root))


def deviatoric_harmonics(amp, mean, delta):
    """Eqs. (48)-(54): (S1, S2, S3) sine and cosine coefficients and the centre."""
    (sx, tx, st, sr), (_, dtau, dt_, dr) = amp, delta
    sx_m, tx_m, st_m, sr_m = mean
    r3 = np.sqrt(3.0)
    s1s = (sx - 0.5 * st * np.cos(dt_) - 0.5 * sr * np.cos(dr)) / r3
    s1c = (st * np.sin(dt_) + sr * np.sin(dr)) / (2.0 * r3)
    s2s = 0.5 * (st * np.cos(dt_) - sr * np.cos(dr))
    s2c = 0.5 * (-st * np.sin(dt_) + sr * np.sin(dr))
    s3s, s3c = tx * np.cos(dtau), -tx * np.sin(dtau)
    centre = np.array([(sx_m - 0.5 * st_m - 0.5 * sr_m) / r3, 0.5 * (st_m - sr_m), tx_m])
    return np.array([s1s, s2s, s3s]), np.array([s1c, s2c, s3c]), centre


def eq40_42(S):
    """Eqs. (40)-(42) on a tensor history in the tube frame."""
    x, t, r = S[..., 0, 0], S[..., 1, 1], S[..., 2, 2]
    return np.stack([np.sqrt(3.0) / 2.0 * (2 * x - t - r) / 3.0, 0.5 * (t - r), S[..., 0, 1]], -1)


PLANES = [(0.3, 0.0), (np.pi / 4, np.pi / 6), (1.2, 2.1), (np.pi / 2, 0.7), (2.5, 4.0)]


@pytest.mark.parametrize("load", range(len(LOADS)))
def test_eqs_11_to_20_match_the_projected_history(load):
    amp, mean, delta = LOADS[load]
    S = history(*tensor_parts(amp, mean, delta))
    for theta, phi in PLANES:
        l, k, n = plane_vectors(theta, phi)
        f, g, p, q, cl_m, ck_m = fgpq(amp, mean, delta, theta, phi)
        np.testing.assert_allclose(
            S @ n @ l, f * np.sin(T) + g * np.cos(T) + cl_m, atol=1e-9
        )  # Eq. (13)
        np.testing.assert_allclose(
            S @ n @ k, p * np.sin(T) + q * np.cos(T) + ck_m, atol=1e-9
        )  # Eq. (14)


@pytest.mark.parametrize("load", range(len(LOADS)))
def test_eqs_23_24_are_the_repository_mcc_and_mce(load):
    amp, mean, delta = LOADS[load]
    S = history(*tensor_parts(amp, mean, delta))
    for theta, phi in PLANES:
        f, g, p, q, cl_m, ck_m = fgpq(amp, mean, delta, theta, phi)
        a, b = eq22_semi_axes(f, g, p, q)
        mcc = shear_amplitude([f, p], [g, q], algorithm="mcc_harmonic")
        mce = shear_amplitude([f, p], [g, q], algorithm="mce_harmonic")
        assert mcc == pytest.approx(a, rel=1e-12, abs=1e-9)  # Eq. (23)
        assert mce == pytest.approx(np.hypot(a, b), rel=1e-12, abs=1e-9)  # Eq. (24)
        assert mce == pytest.approx(np.sqrt(f * f + g * g + p * p + q * q), rel=1e-12, abs=1e-9)
        # Eq. (2.6) of the thesis: the circle centred at (Cl,m, Ck,m), Eq. (21), whose radius is
        # the largest distance of the path from that centre, i.e. the major semi-axis
        l, k, n = plane_vectors(theta, phi)
        radius = np.max(np.hypot(S @ n @ l - cl_m, S @ n @ k - ck_m))
        assert_sampled_radius(radius, a)


@pytest.mark.parametrize("load", range(len(LOADS)))
def test_eqs_40_to_57_deviatoric_path(load):
    amp, mean, delta = LOADS[load]
    M, S_sin, S_cos = tensor_parts(amp, mean, delta)
    S = history(M, S_sin, S_cos)
    u, v, centre = deviatoric_harmonics(amp, mean, delta)
    path = eq40_42(S)
    np.testing.assert_allclose(
        path, centre + np.outer(np.sin(T), u) + np.outer(np.cos(T), v), atol=1e-9
    )  # Eqs. (45)-(54)
    # Eq. (39): sqrt(J2) = |S| on the history
    dev = S - np.trace(S, axis1=1, axis2=2)[:, None, None] / 3.0 * np.eye(3)
    np.testing.assert_allclose(
        np.linalg.norm(path, axis=1), np.sqrt(0.5 * np.sum(dev * dev, axis=(1, 2))), atol=1e-9
    )
    # Eq. (56): semi-axes from the sum of squares and the squared cross product
    h = 0.5 * (u @ u + v @ v)
    cross2 = np.sum(np.cross(u, v) ** 2)
    a, b = np.sqrt(h + np.sqrt(h * h - cross2)), np.sqrt(max(0.0, h - np.sqrt(h * h - cross2)))
    assert sqrt_j2_amplitude(S_sin, S_cos) == pytest.approx(a, rel=1e-10)  # MCC, Eq. (56)
    assert_sampled_radius(np.max(np.linalg.norm(path - centre, axis=1)), a)
    # Eq. (57): MCE = sqrt(a^2 + b^2) = sqrt(sum of the six coefficients squared), which is the
    # combination of the deviatoric harmonic tensors used for the repository's MCE option
    mce = np.sqrt(u @ u + v @ v)
    assert np.hypot(a, b) == pytest.approx(mce, rel=1e-10)
    dsin = S_sin - np.trace(S_sin) / 3.0 * np.eye(3)
    dcos = S_cos - np.trace(S_cos) / 3.0 * np.eye(3)
    assert mce == pytest.approx(np.sqrt(0.5 * (np.sum(dsin**2) + np.sum(dcos**2))), rel=1e-12)


@pytest.mark.parametrize("delta_deg", [0, 30, 45, 60, 90, 120, 180])
def test_eq81_axial_torsion_mce_does_not_depend_on_the_phase(delta_deg):
    sigma_a, tau_a = 250.0, 95.0
    amp, mean = np.array([sigma_a, tau_a, 0.0, 0.0]), np.zeros(4)
    delta = np.radians([0.0, delta_deg, 0.0, 0.0])
    u, v, _ = deviatoric_harmonics(amp, mean, delta)
    np.testing.assert_allclose(u, [sigma_a / np.sqrt(3), 0, tau_a * np.cos(delta[1])], atol=1e-12)
    np.testing.assert_allclose(v, [0, 0, -tau_a * np.sin(delta[1])], atol=1e-12)  # Eqs. (77)-(80)
    assert np.sqrt(u @ u + v @ v) == pytest.approx(np.sqrt(sigma_a**2 / 3 + tau_a**2))  # Eq. (81)
    # MCC (the repository default) does depend on it: line at 0 and 180 deg, axes at 90 deg
    _, S_sin, S_cos = tensor_parts(amp, mean, delta)
    mcc = sqrt_j2_amplitude(S_sin, S_cos)
    if delta_deg in (0, 180):
        assert mcc == pytest.approx(np.sqrt(sigma_a**2 / 3 + tau_a**2))
    if delta_deg == 90:
        assert mcc == pytest.approx(max(sigma_a / np.sqrt(3), tau_a))


@pytest.mark.parametrize("ratio", [0.0, 0.5, 1.0, 3.0])
def test_in_phase_paths_are_lines_and_mcc_equals_mce(ratio):
    """Section 3.3 of the thesis: in-phase loading reduces both paths to a line segment."""
    amp = np.array([200.0, 80.0, 200.0 * ratio, 50.0])
    mean = np.array([30.0, 10.0, 0.0, -20.0])
    delta = np.zeros(4)
    for theta, phi in PLANES:
        f, g, p, q, *_ = fgpq(amp, mean, delta, theta, phi)
        assert abs(f * q - g * p) < 1e-9
        assert shear_amplitude([f, p], [g, q], algorithm="mcc_harmonic") == pytest.approx(
            shear_amplitude([f, p], [g, q], algorithm="mce_harmonic"), abs=1e-9
        )
    u, v, _ = deviatoric_harmonics(amp, mean, delta)
    _, S_sin, S_cos = tensor_parts(amp, mean, delta)
    assert sqrt_j2_amplitude(S_sin, S_cos) == pytest.approx(np.sqrt(u @ u + v @ v))
