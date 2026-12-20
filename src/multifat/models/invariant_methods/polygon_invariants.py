"""Exact invariant reductions for closed convex polygonal load paths (decision d151, step 2b).

For a piecewise-linear periodic stress history given by its ordered vertex tensors S_0, ...,
S_{K-1} (with S_K = S_0):

  - the deviatoric stress tensors s_k = dev(S_k) map isometrically into R^5 via::

        u(s) = [ (sqrt(3)/2) s_xx, (s_yy - s_zz)/2, s_xy, s_xz, s_yz ]

    such that ||u(s)||_2 = sqrt(s:s / 2) = sqrt(J2(s));
  - sqrt(J2,a) under the MCC rule (Papadopoulos et al. 1997, Eqs. 38-39) is the radius of the
    minimum enclosing Euclidean ball of {u(s_k)} in R^5;
  - hydrostatic stress sigma_H = tr(S)/3 is linear in S, so its extrema occur at vertices;
  - the largest principal stress sigma_1(S) is convex on symmetric tensors, so its maximum over
    the period occurs at a vertex.

Repository choices:
  - the minimum enclosing ball is solved exactly by deterministic Welzl's algorithm in the
    affine hull of boundary support points;
  - ``rule="mce"`` is defined only for single-harmonic ellipses (Papuga et al. 2021, Eq. 57)
    and raises ``LoadingScopeError`` on polygonal paths (decision Q3).
"""

from __future__ import annotations

import math

import numpy as np

from ..errors import LoadingScopeError

_SQRT3_HALF = 0.5 * math.sqrt(3.0)
_BALL_EPS = 1e-12


def _sphere_from_boundary(boundary: list[np.ndarray]) -> tuple[np.ndarray, float] | None:
    """Exact minimum enclosing sphere of 1..d+1 affinely independent points, or None if singular."""
    k = len(boundary)
    if k == 0:
        return None
    if k == 1:
        return boundary[0].copy(), 0.0
    if k == 2:
        c = 0.5 * (boundary[0] + boundary[1])
        r = 0.5 * float(np.linalg.norm(boundary[1] - boundary[0]))
        return c, r

    p0 = boundary[0]
    A = np.vstack([p - p0 for p in boundary[1:]])
    gram = A @ A.T
    rhs = 0.5 * np.sum(A * A, axis=1)
    try:
        alpha = np.linalg.solve(gram, rhs)
    except np.linalg.LinAlgError:
        return None
    if not np.all(np.isfinite(alpha)):
        return None
    offset = A.T @ alpha
    return p0 + offset, float(np.linalg.norm(offset))


def enclosing_ball(points: np.ndarray) -> tuple[float, np.ndarray]:
    """Exact minimum enclosing Euclidean ball ``(radius, centre)`` of a ``(K, d)`` point set."""
    pts = np.asarray(points, dtype=float)
    if pts.ndim != 2 or pts.shape[0] == 0:
        raise ValueError("points must have shape (K, d) with K >= 1")
    n_pts, dim = pts.shape
    if n_pts == 1:
        return 0.0, pts[0].copy()

    shift = pts.mean(axis=0)
    shifted = pts - shift
    scale = float(np.max(np.linalg.norm(shifted, axis=1)))
    if scale == 0.0:
        return 0.0, shift.copy()
    normed = shifted / scale

    rng = np.random.default_rng(0)
    ordered = normed[rng.permutation(n_pts)]
    max_support = dim + 1

    def _welzl(idx: int, boundary: list[np.ndarray]) -> tuple[np.ndarray, float]:
        if idx == 0 or len(boundary) == max_support:
            if not boundary:
                return np.zeros(dim, dtype=float), 0.0
            res = _sphere_from_boundary(boundary)
            if res is not None:
                return res
            best_c, best_r = boundary[0].copy(), float("inf")
            for drop in range(len(boundary)):
                sub = _sphere_from_boundary(boundary[:drop] + boundary[drop + 1 :])
                if sub is None:
                    continue
                c_s, r_s = sub
                if (
                    all(float(np.linalg.norm(p - c_s)) <= r_s + 1e-10 for p in boundary)
                    and r_s < best_r
                ):
                    best_c, best_r = c_s, r_s
            return best_c, (0.0 if math.isinf(best_r) else best_r)

        c, r = _welzl(idx - 1, boundary)
        p = ordered[idx - 1]
        if float(np.linalg.norm(p - c)) <= r + _BALL_EPS:
            return c, r
        return _welzl(idx - 1, boundary + [p])

    centre_n, radius_n = _welzl(n_pts, [])
    return float(radius_n * scale), centre_n * scale + shift


def deviatoric_to_5d(S_path: np.ndarray) -> np.ndarray:
    """Map ``(K, 3, 3)`` stress vertices into the isometric 5-D J2 deviatoric space.

    The Euclidean norm of each returned 5-vector equals ``sqrt(J2(s)) = sqrt(s:s / 2)``.
    """
    S = np.asarray(S_path, dtype=float)
    tr3 = np.trace(S, axis1=1, axis2=2) / 3.0
    s_xx = S[:, 0, 0] - tr3
    s_yy = S[:, 1, 1] - tr3
    s_zz = S[:, 2, 2] - tr3
    return np.stack(
        [_SQRT3_HALF * s_xx, 0.5 * (s_yy - s_zz), S[:, 0, 1], S[:, 0, 2], S[:, 1, 2]], axis=1
    )


def polygon_sqrt_j2_amplitude(S_path: np.ndarray, rule: str = "mcc") -> float:
    """Exact sqrt(J2,a) of a polygonal stress path by 5-D enclosing ball (``rule="mcc"``).

    ``rule="mce"`` has no polygon definition and raises ``LoadingScopeError`` (decision Q3).
    """
    if rule == "mce":
        raise LoadingScopeError(
            "sqrt(J2,a) MCE rule is defined only for single-harmonic ellipses (decision Q3)"
        )
    if rule != "mcc":
        raise ValueError(f"unknown sqrt(J2,a) rule {rule!r}; choose ('mcc', 'mce')")
    radius, _ = enclosing_ball(deviatoric_to_5d(S_path))
    return float(radius)


def polygon_hydrostatic_extrema(S_path: np.ndarray) -> tuple[float, float, float]:
    """Exact ``(sigma_H_a, sigma_H_m, sigma_H_max)`` from the vertices of a polygonal path."""
    S = np.asarray(S_path, dtype=float)
    sigma_h = np.trace(S, axis1=1, axis2=2) / 3.0
    h_max = float(np.max(sigma_h))
    h_min = float(np.min(sigma_h))
    return 0.5 * (h_max - h_min), 0.5 * (h_max + h_min), h_max


def polygon_peak_principal_stress(S_path: np.ndarray) -> float:
    """Exact maximum over the polygon of the largest principal stress (convexity of lambda_max)."""
    S = np.asarray(S_path, dtype=float)
    return float(np.max(np.linalg.eigvalsh(S)[:, -1]))
