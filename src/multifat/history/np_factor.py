"""Non-proportionality measures of a strain path: Itoh et al. (1995) and Kanazawa et al. (1979).

T. Itoh, M. Sakane, M. Ohnami, D.F. Socie, Nonproportional low cycle fatigue criterion for type 304
stainless steel, J. Eng. Mater. Technol. 117 (1995) 285-292, doi:10.1115/1.2804541,
Eqs. (1)-(3) and (10) and the Appendix::

    eps_I(t)   = |eps_1(t)|  if |eps_1(t)| >= |eps_3(t)|,  |eps_3(t)| otherwise           (2)
    eps_Imax   = max_t eps_I(t),  reached at t = A                                       (3)
    Delta eps_I = max_t [ eps_Imax - cos xi(t) eps_I(t) ]                                 (1)
    f_NP       = 1.57 / (T eps_Imax) int_0^T |sin xi(t)| eps_I(t) dt                      (10)

eps_1 >= eps_2 >= eps_3 are the principal strains and xi(t) is the angle between eps_Imax and
eps_I(t) on Mohr's circle, i.e. twice the angle between their principal directions (Appendix,
Fig. A2). f_NP is 0 for proportional loading and about 1 for the circular (90 deg out-of-phase)
path in the gamma/sqrt(3)-eps plane; Delta eps_I is the range of the normal strain on the plane of
eps_Imax (Fig. 3). Only the path measures are implemented: the strain parameter
Delta eps_NP = (1 + alpha f_NP) Delta eps_I (Eq. 9) is a low-cycle criterion whose material
constant alpha is the additional cyclic hardening under 90 deg out-of-phase strain control, and is
not part of this module.

K. Kanazawa, K.J. Miller, M.W. Brown, Cyclic deformation of 1% Cr-Mo-V steel under out-of-phase
loads, Fatigue Fract. Eng. Mater. Struct. 2 (1979) 217-228, doi:10.1111/j.1460-2695.1979.tb01357.x,
p. 224 and Eq. (10)::

    F = (shear strain range at 45 deg to the maximum shear plane) / (maximum shear strain range)
    F^2 = [l^2 + (1+nu)^2 - sqrt(((1+nu)^2 - l^2)^2 + (2 l (1+nu) cos phi)^2)]
        / [l^2 + (1+nu)^2 + sqrt(((1+nu)^2 - l^2)^2 + (2 l (1+nu) cos phi)^2)]      (10)

for eps = eps_a sin(wt), gamma = gamma_a sin(wt - phi), l = gamma_a / eps_a. F = 0 in phase and
F = 1 for phi = 90 deg and l = 1 + nu (equal shear strain range on every plane).

Repository choices:
  - cos xi(t) eps_I(t) is evaluated as s_A d(t) cos(2 theta(t)), with d(t) the signed dominant
    principal strain of Eq. (2), s_A the sign of d(A) and theta(t) the angle between the principal
    directions of d(t) and d(A). This is the normal strain on the plane of eps_Imax in plane
    strain paths and reproduces the signs of Table A1 (cos xi = -1 at the vertex opposite to A).
    In three dimensions theta is the angle between the two principal directions, so the factor is
    invariant under a rotation of the frame; Itoh et al. treat only thin tubes (axial-torsion);
  - the history is sampled uniformly in time over one period and the integral of Eq. (10) is the
    sample mean (rectangle rule on a periodic sample); the constant is the printed 1.57, not
    pi/2, so the circular path gives 0.9995 and not 1;
  - equal |eps_1| and |eps_3| select eps_1 (the >= of Eq. 2). When eps_Imax is reached at several
    instants, A is the one that gives the largest Delta eps_I (A and B are "the times maximizing
    the strain range", p. 287), then the first;
  - a dominant principal strain with a repeated eigenvalue (e.g. equal-biaxial straining) has no
    unique direction; NumPy's eigenvector is used and the result is then not defined by the paper;
  - a history with eps_Imax = 0 returns f_NP = 0 and Delta eps_I = 0.
  - Kanazawa F: the planes are those perpendicular to the free surface (normal and shear direction
    in the surface plane), the planes of Eq. (10); the shear strain range of a plane is the range
    over the sampled cycle of its engineering shear strain, and the 45 deg plane is the one 45 deg
    from the plane of maximum range. The plane angle is scanned on a 0.25 deg grid and refined.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

ITOH_CONSTANT = 1.57  # normalisation of Eq. (10), as printed
TIE_TOL = 1e-9  # relative tolerance of the ties of Eq. (2) and Eq. (3)


@dataclass(frozen=True)
class ItohNPFactor:
    """Path measures of Itoh et al. (1995): f_NP (Eq. 10) and Delta eps_I (Eq. 1)."""

    f_np: float
    delta_eps_I: float
    eps_I_max: float
    i_max: int


def _dominant(E_hist: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Signed dominant principal strain d(t) (Eq. 2) and its unit principal direction."""
    eig, vec = np.linalg.eigh(E_hist)  # ascending eigenvalues
    lo, hi = eig[:, 0], eig[:, -1]
    scale = np.maximum(np.abs(lo), np.abs(hi))
    use_hi = np.abs(hi) >= np.abs(lo) - TIE_TOL * scale  # Eq. (2): eps_1 when |eps_1| >= |eps_3|
    rows = np.arange(E_hist.shape[0])
    col = np.where(use_hi, eig.shape[1] - 1, 0)
    return eig[rows, col], vec[rows, :, col]


def _mohr(direction: np.ndarray, ref: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """cos(2 theta) and |sin(2 theta)|, theta the angle between two principal directions."""
    c = np.clip(np.abs(direction @ ref), 0.0, 1.0)
    return 2.0 * c * c - 1.0, 2.0 * c * np.sqrt(1.0 - c * c)


def itoh_np_factor(E_hist: np.ndarray) -> ItohNPFactor:
    """Non-proportionality factor f_NP and principal strain range Delta eps_I of a strain history.

    Parameters
    ----------
    E_hist : ndarray, shape (N, 3, 3)
        Strain tensor sampled uniformly in time over one period of the cycle.

    Returns
    -------
    ItohNPFactor
        ``f_np`` (Eq. 10), ``delta_eps_I`` (Eq. 1, in the unit of ``E_hist``), ``eps_I_max``
        (Eq. 3) and the sample index ``i_max`` of the instant A.
    """
    E_hist = np.asarray(E_hist, dtype=float)
    if E_hist.ndim != 3 or E_hist.shape[1:] != (3, 3) or E_hist.shape[0] < 2:
        raise ValueError("E_hist must have shape (N, 3, 3) with N >= 2")
    E_hist = 0.5 * (E_hist + np.swapaxes(E_hist, 1, 2))
    d, n = _dominant(E_hist)
    eps_I = np.abs(d)  # Eq. (2)
    eps_I_max = float(eps_I.max())  # Eq. (3)
    if eps_I_max == 0.0:
        return ItohNPFactor(f_np=0.0, delta_eps_I=0.0, eps_I_max=0.0, i_max=0)
    best = None
    for a in np.flatnonzero(eps_I >= eps_I_max * (1.0 - TIE_TOL)):
        cos2, sin2 = _mohr(n, n[a])
        normal = np.sign(d[a]) * d * cos2  # cos xi(t) eps_I(t), signed as in Table A1
        delta = float(np.max(eps_I_max - normal))  # Eq. (1)
        if best is None or delta > best[0] * (1.0 + TIE_TOL):
            best = (delta, int(a), sin2)
    delta_eps_I, i_max, sin2 = best
    f_np = ITOH_CONSTANT / eps_I_max * float(np.mean(sin2 * eps_I))  # Eq. (10)
    return ItohNPFactor(f_np=f_np, delta_eps_I=delta_eps_I, eps_I_max=eps_I_max, i_max=i_max)


def _plane_shear(E_hist: np.ndarray, surface_normal: np.ndarray, theta: np.ndarray) -> np.ndarray:
    """Engineering shear strain history on surface-normal planes at angles theta, (N, len(theta))."""
    z = np.asarray(surface_normal, dtype=float)
    z = z / np.linalg.norm(z)
    helper = np.array([1.0, 0.0, 0.0]) if abs(z[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    e1 = np.cross(z, helper)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(z, e1)
    n = np.outer(np.cos(theta), e1) + np.outer(np.sin(theta), e2)  # plane normals in the surface
    t = np.cross(z, n)  # shear directions in the surface
    return 2.0 * np.einsum("ki,nij,kj->nk", n, E_hist, t)


def kanazawa_rotation_factor(
    E_hist: np.ndarray, surface_normal: tuple[float, float, float] = (0.0, 0.0, 1.0)
) -> float:
    """Rotation factor F of Kanazawa et al. (1979) of a strain history at a free surface.

    Parameters
    ----------
    E_hist : ndarray, shape (N, 3, 3)
        Strain tensor sampled over one period of the cycle.
    surface_normal : sequence of 3 floats
        Normal of the free surface; the planes considered are perpendicular to it.

    Returns
    -------
    float
        Shear strain range at 45 deg to the plane of maximum shear strain range, over that maximum
        range (0 for a zero history).
    """
    E_hist = np.asarray(E_hist, dtype=float)
    if E_hist.ndim != 3 or E_hist.shape[1:] != (3, 3) or E_hist.shape[0] < 2:
        raise ValueError("E_hist must have shape (N, 3, 3) with N >= 2")
    E_hist = 0.5 * (E_hist + np.swapaxes(E_hist, 1, 2))

    def ranges(theta):
        g = _plane_shear(E_hist, surface_normal, np.atleast_1d(theta))
        return g.max(axis=0) - g.min(axis=0)

    grid = np.radians(np.arange(0.0, 180.0, 0.25))
    r = ranges(grid)
    if r.max() == 0.0:
        return 0.0
    best = grid[int(np.argmax(r))]
    step = np.radians(0.25)
    for _ in range(40):  # golden-free bracketing refinement of the maximum
        cand = best + np.array([-step, 0.0, step])
        best = cand[int(np.argmax(ranges(cand)))]
        step *= 0.5
    return float(ranges(best + np.pi / 4)[0] / ranges(best)[0])


def kanazawa_F_sinusoidal(lam: float, phi: float, nu: float) -> float:
    """Closed form of F for sinusoidal axial-torsion straining, Kanazawa et al. (1979) Eq. (10).

    ``lam`` is gamma_a / eps_a, ``phi`` the phase of the shear strain (radians) and ``nu`` the
    Poisson ratio of the transverse strain.
    """
    a = lam * lam + (1.0 + nu) ** 2
    root = np.sqrt(((1.0 + nu) ** 2 - lam * lam) ** 2 + (2.0 * lam * (1.0 + nu) * np.cos(phi)) ** 2)
    return float(np.sqrt(max(a - root, 0.0) / (a + root)))
