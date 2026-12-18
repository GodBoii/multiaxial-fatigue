"""PDMR (Dong, Wei & Hong 2010, IJF 32:720-734) on a piecewise-linear path, as read from Sec. 3.1
steps (1)-(7) p.723 and the worked examples of Sec. 4 (pp.725-729).

Reading used (each item is flagged INFERRED in the dossier where the paper is not explicit):
 * mapped space: x = (sigma, sqrt(beta)*tau) (Eq. 1: dS = sqrt(dsigma^2 + beta dtau^2)); here a
   general diagonal weight vector w is applied to the components: x_k = sqrt(w_k) * c_k.
 * in every block (sub-history) the pair of points with the largest distance is found (ASTM example
   step (1): "Find the maximum range within the entire load history"); the earlier one is the
   reference P, the later one Q; ties -> earliest P, then earliest Q.
 * walking from P towards Q the distance from P must increase monotonically; at a local maximum R
   (turning point, TP) the walk jumps to R*, the first later point whose distance from P equals |PR|
   (projected turning point, PTP); R..R* becomes a new block; the virtual path R->R* (arc of radius
   |PR| about P, or its chord) is added to the path length.
 * half cycle: range |PQ|, path length = real segments + virtual segments; the parts before P,
   after Q, and every excursion R..R* are counted recursively.
The path is a polyline given by vertices; sub-blocks may start/end inside a segment.
"""

from __future__ import annotations

import numpy as np


class Poly:
    def __init__(self, V):
        self.V = np.asarray(V, float)

    def point(self, s):
        """Point at parameter s in [0, n-1] (s = vertex index + fraction)."""
        n = len(self.V) - 1
        s = min(max(s, 0.0), n)
        k = min(int(np.floor(s)), n - 1)
        f = s - k
        return (1 - f) * self.V[k] + f * self.V[k + 1]

    def nodes(self, a, b):
        """Parameters of block end points and interior vertices in [a, b]."""
        ks = [float(k) for k in range(int(np.ceil(a)), int(np.floor(b)) + 1) if a < k < b]
        return [a] + ks + [b]

    def length(self, a, b):
        ns = self.nodes(a, b)
        return float(
            sum(
                np.linalg.norm(self.point(ns[i + 1]) - self.point(ns[i]))
                for i in range(len(ns) - 1)
            )
        )


def _first_return(poly, P, r, a, b, tol=1e-12):
    """First parameter s in (a, b] where |x(s)-P| >= r (crossing from below)."""
    ns = poly.nodes(a, b)
    for i in range(len(ns) - 1):
        s0, s1 = ns[i], ns[i + 1]
        x0, x1 = poly.point(s0), poly.point(s1)
        d1 = np.linalg.norm(x1 - P)
        if d1 >= r - tol:
            # solve |x0 + t (x1-x0) - P| = r on [0,1], take smallest t with d>=r
            u = x1 - x0
            w = x0 - P
            A = u @ u
            B = 2 * (u @ w)
            C = w @ w - r * r
            disc = max(B * B - 4 * A * C, 0.0)
            t = (-B + np.sqrt(disc)) / (2 * A)  # upward crossing = larger root (q convex)
            t = min(max(t, 0.0), 1.0)
            return s0 + t * (s1 - s0)
    return None


def _walk(poly, a, b, tol=1e-12):
    """Walk from P=x(a) to Q=x(b); return (path_len_real, virt_arc, virt_chord, excursions)."""
    P = poly.point(a)
    real = arc = chord = 0.0
    exc = []
    s = a
    while s < b - 1e-12:
        ns = [n for n in poly.nodes(s, b)]
        s_next = ns[1]
        x0, x1 = poly.point(s), poly.point(s_next)
        d0, d1 = np.linalg.norm(x0 - P), np.linalg.norm(x1 - P)
        # within one straight segment distance from P is convex in t: may decrease then increase,
        # or increase then (only if P not on line) ... find interior maximum if any
        u = x1 - x0
        w = x0 - P
        # derivative of |w+tu|^2 at t=0: 2 w.u
        if (w @ u) < -tol * max(1.0, np.linalg.norm(u)) and d0 > tol:
            # distance decreases right away: turning point at s
            r = d0
            s_star = _first_return(poly, P, r, s, b)
            if s_star is None:
                raise RuntimeError("no PTP before Q: Q is not the max distance from P")
            R, Rs = poly.point(s), poly.point(s_star)
            ch = float(np.linalg.norm(Rs - R))
            ang = np.arccos(np.clip(((R - P) @ (Rs - P)) / (r * r), -1, 1)) if r > 0 else 0.0
            arc += r * ang
            chord += ch
            exc.append((s, s_star))
            s = s_star
            continue
        # distance increasing along this segment (convex => stays increasing to x1)
        real += float(np.linalg.norm(x1 - x0))
        s = s_next
    return real, arc, chord, exc


def pdmr(poly, a=None, b=None, out=None, depth=0, tol=1e-12):
    if out is None:
        out = []
    if a is None:
        a, b = 0.0, float(len(poly.V) - 1)
    if b - a < 1e-12:
        return out
    ns = poly.nodes(a, b)
    X = np.array([poly.point(s) for s in ns])
    if len(ns) < 2:
        return out
    D = np.linalg.norm(X[:, None, :] - X[None, :, :], axis=2)
    iu = np.triu_indices(len(ns), 1)
    dmax = D[iu].max()
    if dmax < 1e-12:
        return out
    # earliest P, then earliest Q among (near-)maximal pairs
    cand = [(i, j) for i, j in zip(*iu) if D[i, j] >= dmax * (1 - 1e-9)]
    i, j = min(cand)
    sP, sQ = ns[i], ns[j]
    real, arc, chord, exc = _walk(poly, sP, sQ)
    out.append(
        dict(
            range=float(D[i, j]),
            sP=sP,
            sQ=sQ,
            real=real,
            len_arc=real + arc,
            len_chord=real + chord,
            depth=depth,
            exc=exc,
        )
    )
    pdmr(poly, a, sP, out, depth + 1)
    for r0, r1 in exc:
        pdmr(poly, r0, r1, out, depth + 1)
    pdmr(poly, sQ, b, out, depth + 1)
    return out


def label(s, names):
    k = int(round(s))
    if abs(s - k) < 1e-9 and k < len(names):
        return names[k]
    k = int(np.floor(s))
    return f"{names[k]}{names[k+1]}@{s-k:.3f}"
