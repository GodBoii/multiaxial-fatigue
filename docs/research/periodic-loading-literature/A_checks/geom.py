"""Independent reference implementations of the 2-D shear-path amplitude definitions.

Used only for the literature checks of dossier A (no repo code imported).
"""

from __future__ import annotations

import itertools
import math
import random

import numpy as np


def _circle2(p, q):
    c = 0.5 * (p + q)
    return c, 0.5 * float(np.linalg.norm(p - q))


def _circle3(a, b, c):
    """Circumcircle of a triangle; None if collinear."""
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-14 * max(1.0, np.abs([ax, ay, bx, by, cx, cy]).max() ** 2):
        return None
    ux = (
        (ax * ax + ay * ay) * (by - cy)
        + (bx * bx + by * by) * (cy - ay)
        + (cx * cx + cy * cy) * (ay - by)
    ) / d
    uy = (
        (ax * ax + ay * ay) * (cx - bx)
        + (bx * bx + by * by) * (ax - cx)
        + (cx * cx + cy * cy) * (bx - ax)
    ) / d
    ctr = np.array([ux, uy])
    return ctr, float(np.linalg.norm(a - ctr))


def mcc_papadopoulos(P, rtol=1e-12):
    """Papadopoulos (1998) p.276 steps (1)-(4): all pair-diameter circles and all
    triangle circumcircles; keep those containing every vertex; take the smallest."""
    P = np.asarray(P, float)
    scale = max(1.0, float(np.abs(P).max()))
    cands = []
    for i, j in itertools.combinations(range(len(P)), 2):
        cands.append(_circle2(P[i], P[j]))
    for i, j, k in itertools.combinations(range(len(P)), 3):
        c = _circle3(P[i], P[j], P[k])
        if c is not None:
            cands.append(c)
    best = None
    for c, r in cands:
        if np.all(np.linalg.norm(P - c, axis=1) <= r + rtol * scale):
            if best is None or r < best[1]:
                best = (c, r)
    return best


def mcc_welzl(P, seed=0):
    """Iterative randomised incremental algorithm (Bernasconi & Papadopoulos 2005, Sect. 3.4)."""
    P = [np.asarray(p, float) for p in np.unique(np.asarray(P, float), axis=0)]
    rng = random.Random(seed)
    rng.shuffle(P)
    scale = max(1.0, max(float(np.abs(p).max()) for p in P))
    eps = 1e-12 * scale

    def inside(c, p):
        return float(np.linalg.norm(p - c[0])) <= c[1] + eps

    if len(P) == 1:
        return P[0], 0.0
    c = _circle2(P[0], P[1])
    for i in range(2, len(P)):
        if inside(c, P[i]):
            continue
        q = P[i]
        c = (q, 0.0)
        for j in range(i):
            if inside(c, P[j]):
                continue
            q2 = P[j]
            c = _circle2(q, q2)
            for k in range(j):
                if inside(c, P[k]):
                    continue
                c3 = _circle3(q, q2, P[k])
                if c3 is None:  # collinear: take the widest pair
                    c3 = max(
                        (_circle2(q, q2), _circle2(q, P[k]), _circle2(q2, P[k])),
                        key=lambda z: z[1],
                    )
                c = c3
    return c


def hull(P):
    from scipy.spatial import ConvexHull

    P = np.unique(np.asarray(P, float), axis=0)
    if len(P) < 3:
        return P
    try:
        return P[ConvexHull(P).vertices]
    except Exception:  # collinear
        d = P - P.mean(0)
        u = np.linalg.svd(d)[2][0]
        s = d @ u
        return P[[np.argmin(s), np.argmax(s)]]


def mcc(P):
    return mcc_welzl(hull(P))


def longest_chords(P, rtol=1e-12):
    """All vertex pairs whose distance equals the diameter (ties kept)."""
    P = np.asarray(P, float)
    D = np.linalg.norm(P[:, None] - P[None], axis=2)
    dmax = D.max()
    idx = [(i, j) for i, j in zip(*np.where(D >= dmax * (1 - rtol))) if i < j]
    return dmax, idx


def longest_projection_means(P, rtol=1e-12):
    """Longest Projection proposal: amplitude = diameter/2; for each maximising
    line through O the mean vector is the midpoint of the projection interval."""
    P = np.asarray(P, float)
    dmax, pairs = longest_chords(P, rtol)
    out = []
    for i, j in pairs:
        u = (P[j] - P[i]) / np.linalg.norm(P[j] - P[i])
        s = P @ u
        out.append(0.5 * (s.max() + s.min()) * u)
    return dmax / 2, out


def mrh(P, nphi=36000):
    """Araujo et al. (2011) Eqs. (6)-(8): max over phi of sqrt(a1^2 + a2^2)."""
    H = hull(P)
    phi = np.linspace(0, np.pi / 2, nphi, endpoint=False)
    u1 = np.stack([np.cos(phi), np.sin(phi)], 1)
    u2 = np.stack([-np.sin(phi), np.cos(phi)], 1)
    s1, s2 = H @ u1.T, H @ u2.T
    a1 = 0.5 * (s1.max(0) - s1.min(0))
    a2 = 0.5 * (s2.max(0) - s2.min(0))
    t = np.sqrt(a1**2 + a2**2)
    k = int(np.argmax(t))
    return float(t[k]), float(phi[k]), float(t.min())


def rect_hull_at(P, phi):
    u1 = np.array([math.cos(phi), math.sin(phi)])
    u2 = np.array([-math.sin(phi), math.cos(phi)])
    s1, s2 = P @ u1, P @ u2
    return math.hypot(0.5 * (s1.max() - s1.min()), 0.5 * (s2.max() - s2.min()))
