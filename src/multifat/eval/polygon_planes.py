"""Plane quantities of a closed polygonal load path (decision d151, design note step 2b).

On a candidate plane (local ``z`` = normal) every linear quantity of the stress is linear along
each segment of the path, so its extrema over the period are at the vertices. The shear vector
``(tau_xz, tau_yz)`` traces a closed polygon whose amplitude follows the method's rule
(``np_shear_rule``):

- ``"longest_chord"``: half the largest distance between two vertices of the shear polygon (the
  range of the shear over the cycle); the reference point is the midpoint of that chord;
- ``"mcc"``: the radius of the minimum circumscribed circle of the shear polygon (Papadopoulos
  1998), centred at its centre. The circle of a polygon is the circle of its vertices: it passes
  through two of them as a diameter or through three of them (Bernasconi & Papadopoulos 2005).

Both are written as the two load steps of ``prepare_planes``: the shear components are the
reference point plus and minus the half span along a unit direction, the normal component the
vertex maximum and minimum. The in-plane components (``xx``, ``yy``, ``xy``) have no two-step
meaning on a polygon and are set to NaN, so a method that read them would show it at once.

Repository choices:
  - the reference (mean) shear of the chord rule is the midpoint of the longest chord, which is
    not unique on a general polygon; the methods enabled for polygons do not read it;
  - the direction of the shear span is that of the longest chord (chord rule) or of the
    farthest vertex from the circle centre (``mcc``); only its norm enters the methods;
  - ``rss`` (the root-sum-square of ellipse semi-axes) has no polygon definition and raises
    ``LoadingScopeError`` (maintainer decision, 18 December 2026).
"""

from __future__ import annotations

from itertools import combinations

import numpy as np

from multifat.models.errors import LoadingScopeError

_TOL = 1e-12


def longest_chord(points: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Half span, midpoint and unit direction of the longest chord of (P, K, 2) point sets."""
    diff = points[:, :, None, :] - points[:, None, :, :]
    dist = np.sqrt(np.sum(diff * diff, axis=-1))
    flat = dist.reshape(len(points), -1).argmax(axis=1)
    k = points.shape[1]
    i, j = np.divmod(flat, k)
    rows = np.arange(len(points))
    a, b = points[rows, i], points[rows, j]
    span = dist[rows, i, j]
    with np.errstate(invalid="ignore", divide="ignore"):
        direction = np.where(span[:, None] > 0, (a - b) / span[:, None], [[1.0, 0.0]])
    return 0.5 * span, 0.5 * (a + b), direction


_BRUTE_FORCE_MAX = 12


def _circle_of(points: list[np.ndarray]) -> tuple[np.ndarray, float]:
    """Smallest circle through 1, 2 or 3 points on its boundary (collinear triple: widest pair)."""
    if len(points) == 1:
        return points[0], 0.0
    if len(points) == 2:
        c = 0.5 * (points[0] + points[1])
        return c, float(np.linalg.norm(points[0] - c))
    a, b, c = points
    d = 2.0 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    scale = max(float(np.max(np.abs(np.array(points)))), 1.0)
    if abs(d) <= _TOL * scale**2:
        pairs = [(a, b), (a, c), (b, c)]
        p, q = max(pairs, key=lambda pq: float(np.linalg.norm(pq[0] - pq[1])))
        return _circle_of([p, q])
    aa, bb, cc = a @ a, b @ b, c @ c
    ux = (aa * (b[1] - c[1]) + bb * (c[1] - a[1]) + cc * (a[1] - b[1])) / d
    uy = (aa * (c[0] - b[0]) + bb * (a[0] - c[0]) + cc * (b[0] - a[0])) / d
    centre = np.array([ux, uy])
    return centre, float(np.linalg.norm(a - centre))


def _minimum_circle_incremental(pts: np.ndarray) -> tuple[float, np.ndarray]:
    """Exact minimum enclosing circle of one point set (incremental algorithm of Welzl, in its
    iterative form, on a fixed pseudo-random order so that results are reproducible)."""
    order = np.random.default_rng(0).permutation(len(pts))
    p = [pts[i] for i in order]
    scale = max(float(np.max(np.abs(pts))), 1.0)

    def outside(q, c, r):
        return float(np.linalg.norm(q - c)) > r * (1.0 + 1e-12) + 1e-12 * scale

    c, r = _circle_of([p[0]])
    for i in range(1, len(p)):
        if not outside(p[i], c, r):
            continue
        c, r = _circle_of([p[i]])
        for j in range(i):
            if not outside(p[j], c, r):
                continue
            c, r = _circle_of([p[i], p[j]])
            for m in range(j):
                if outside(p[m], c, r):
                    c, r = _circle_of([p[i], p[j], p[m]])
    return r, c


def minimum_circle(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Radius and centre of the minimum circumscribed circle of each (P, K, 2) point set.

    Exact. For the vertices of a load path (K <= 12) every circle through two vertices as a
    diameter or through three vertices is a candidate and the smallest enclosing one is kept,
    vectorised over the planes; larger sets use the incremental algorithm plane by plane.
    """
    n_sets, k, _ = points.shape
    if k > _BRUTE_FORCE_MAX:
        found = [_minimum_circle_incremental(pts) for pts in points]
        return np.array([f[0] for f in found]), np.array([f[1] for f in found])
    n_candidates = k * (k - 1) // 2 + k * (k - 1) * (k - 2) // 6
    chunk = max(1, int(4_000_000 // max(1, n_candidates * k)))
    if n_sets > chunk:  # bound the memory of the candidate-by-vertex distance table
        parts = [_minimum_circle_brute(points[i : i + chunk]) for i in range(0, n_sets, chunk)]
        return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
    return _minimum_circle_brute(points)


def _minimum_circle_brute(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Exhaustive search over the circles through two or three vertices (see minimum_circle)."""
    n_sets, k, _ = points.shape
    scale = np.maximum(np.max(np.abs(points), axis=(1, 2)), 1.0)
    pi, pj = np.array(list(combinations(range(k), 2)), dtype=int).reshape(-1, 2).T
    c_pair = 0.5 * (points[:, pi] + points[:, pj])  # (P, Np, 2)
    r_pair = np.linalg.norm(points[:, pi] - c_pair, axis=-1)
    centres_list, radii_list = [c_pair], [r_pair]
    if k >= 3:
        ti, tj, tm = np.array(list(combinations(range(k), 3)), dtype=int).reshape(-1, 3).T
        a, b, c = points[:, ti], points[:, tj], points[:, tm]  # (P, Nt, 2)
        ax, ay, bx, by, cx, cy = a[..., 0], a[..., 1], b[..., 0], b[..., 1], c[..., 0], c[..., 1]
        d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        aa, bb, cc = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
        with np.errstate(invalid="ignore", divide="ignore"):
            ux = (aa * (by - cy) + bb * (cy - ay) + cc * (ay - by)) / d
            uy = (aa * (cx - bx) + bb * (ax - cx) + cc * (bx - ax)) / d
        centre = np.stack([ux, uy], axis=-1)
        ok = np.abs(d) > _TOL * scale[:, None] ** 2
        radius = np.where(
            ok, np.linalg.norm(a - np.where(ok[..., None], centre, 0.0), axis=-1), np.inf
        )
        centres_list.append(np.where(ok[..., None], centre, 0.0))
        radii_list.append(radius)
    centres_arr = np.concatenate(centres_list, axis=1)  # (P, C, 2)
    radii_arr = np.concatenate(radii_list, axis=1)  # (P, C)
    gap = points[:, None, :, :] - centres_arr[:, :, None, :]
    reach = np.sqrt(np.sum(gap * gap, axis=-1)).max(axis=2)  # farthest vertex from each centre
    encloses = reach <= radii_arr * (1.0 + 1e-9) + 1e-9 * scale[:, None]
    radii_arr = np.where(encloses & np.isfinite(radii_arr), radii_arr, np.inf)
    best = radii_arr.argmin(axis=1)
    rows = np.arange(n_sets)
    return radii_arr[rows, best], centres_arr[rows, best]


def polygon_plane_steps(path_rot: np.ndarray, shear_rule: str) -> tuple[np.ndarray, np.ndarray]:
    """Two load steps per plane from the rotated vertex tensors (P, K, 3, 3).

    Returns ``(T0, T1)`` of shape (P, 3, 3): normal ``zz`` at its vertex maximum and minimum,
    shear ``xz, yz`` at the reference point plus and minus the half span of the rule, in-plane
    components NaN.
    """
    if shear_rule not in ("longest_chord", "mcc"):
        raise LoadingScopeError(
            f"shear rule {shear_rule!r} has no definition on a polygonal path (d151)"
        )
    shear = np.stack([path_rot[:, :, 0, 2], path_rot[:, :, 1, 2]], axis=-1)  # (P, K, 2)
    if shear_rule == "longest_chord":
        half, centre, direction = longest_chord(shear)
    else:
        half, centre = minimum_circle(shear)
        gap = shear - centre[:, None, :]
        far = np.sqrt(np.sum(gap * gap, axis=-1)).argmax(axis=1)
        vec = gap[np.arange(len(shear)), far]
        norm = np.linalg.norm(vec, axis=1)
        with np.errstate(invalid="ignore", divide="ignore"):
            direction = np.where(norm[:, None] > 0, vec / norm[:, None], [[1.0, 0.0]])
    T0 = np.full((len(path_rot), 3, 3), np.nan)
    T1 = np.full((len(path_rot), 3, 3), np.nan)
    for col, (i, j) in enumerate(((0, 2), (1, 2))):
        T0[:, i, j] = T0[:, j, i] = centre[:, col] + half * direction[:, col]
        T1[:, i, j] = T1[:, j, i] = centre[:, col] - half * direction[:, col]
    normal = path_rot[:, :, 2, 2]
    T0[:, 2, 2], T1[:, 2, 2] = normal.max(axis=1), normal.min(axis=1)
    return T0, T1


def rotate_path(path: np.ndarray, rots: np.ndarray, rots_t: np.ndarray) -> np.ndarray:
    """R.T @ S_k @ R for every plane and vertex: (P, K, 3, 3)."""
    return rots_t[:, None] @ np.asarray(path, dtype=float)[None] @ rots[:, None]


def polygon_seed_tensors(path: np.ndarray) -> list[np.ndarray]:
    """Tensors whose principal and Mohr-circle planes seed the plane search of a polygon case:
    the vertices and every vertex-to-vertex difference."""
    verts = [np.asarray(v, dtype=float) for v in path]
    return verts + [a - b for a, b in combinations(verts, 2)]
