"""Exact minimum circumscribed circle (2-D) by Welzl's algorithm (iterative move-to-front form)."""

import numpy as np


def _circle2(a, b):
    c = (a + b) / 2.0
    return c, float(np.linalg.norm(a - c))


def _circle3(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-14:
        # collinear: take the widest pair
        pairs = [(a, b), (a, c), (b, c)]
        best = max(pairs, key=lambda p: np.linalg.norm(p[0] - p[1]))
        return _circle2(*best)
    ux = (
        (ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)
    ) / d
    uy = (
        (ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)
    ) / d
    o = np.array([ux, uy])
    return o, float(np.linalg.norm(a - o))


def mcc(points, seed=0):
    """Return (centre, radius) of the minimum circle enclosing the 2-D points."""
    p = np.unique(np.asarray(points, float), axis=0)
    rng = np.random.default_rng(seed)
    p = p[rng.permutation(len(p))]
    eps = 1e-10
    if len(p) == 1:
        return p[0].copy(), 0.0
    o, r = _circle2(p[0], p[1])
    for i in range(len(p)):
        if np.linalg.norm(p[i] - o) <= r * (1 + eps) + eps:
            continue
        o, r = p[i].copy(), 0.0
        for j in range(i):
            if np.linalg.norm(p[j] - o) <= r * (1 + eps) + eps:
                continue
            o, r = _circle2(p[i], p[j])
            for k in range(j):
                if np.linalg.norm(p[k] - o) <= r * (1 + eps) + eps:
                    continue
                o, r = _circle3(p[i], p[j], p[k])
    return o, r
