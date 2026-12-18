"""Reproduction checks for Meggiolaro & Castro 2012, Part I (IJF 42:217-226).

All lambda ratios are (Mises range)/(longest chord L), Part I p.220.
Paths are 2D closed polygons in a reduced deviatoric sub-space (Eq. 8/9).
"""

import itertools
import numpy as np
from scipy.optimize import minimize, brentq

# ---------------------------------------------------------------- geometry


def longest_chord(V):
    best = (0.0, None)
    for i, j in itertools.combinations(range(len(V)), 2):
        d = np.linalg.norm(V[i] - V[j])
        if d > best[0] + 1e-12:
            best = (d, (i, j))
    return best


def min_ball_2d(V):
    """Exact minimum enclosing circle by brute force over 2- and 3-point circles."""
    V = np.asarray(V, float)
    best = (np.inf, None)

    def ok(c, r):
        return np.all(np.linalg.norm(V - c, axis=1) <= r * (1 + 1e-9) + 1e-12)

    for i, j in itertools.combinations(range(len(V)), 2):
        c = (V[i] + V[j]) / 2
        r = np.linalg.norm(V[i] - c)
        if r < best[0] and ok(c, r):
            best = (r, c)
    for i, j, k in itertools.combinations(range(len(V)), 3):
        A, B, C = V[i], V[j], V[k]
        d = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]))
        if abs(d) < 1e-14:
            continue
        ux = ((A @ A) * (B[1] - C[1]) + (B @ B) * (C[1] - A[1]) + (C @ C) * (A[1] - B[1])) / d
        uy = ((A @ A) * (C[0] - B[0]) + (B @ B) * (A[0] - C[0]) + (C @ C) * (B[0] - A[0])) / d
        c = np.array([ux, uy])
        r = np.linalg.norm(A - c)
        if r < best[0] and ok(c, r):
            best = (r, c)
    return best


def _ellipse_ok(V, c, th, a, b):
    R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    Q = (V - c) @ R.T
    return np.max((Q[:, 0] / a) ** 2 + (Q[:, 1] / b) ** 2)


def mfe_2d(V, n_starts=40, seed=0):
    """Minimum F-norm ellipse: min a^2+b^2 s.t. all vertices inside (convexity: vertices suffice)."""
    V = np.asarray(V, float)
    rng = np.random.default_rng(seed)
    r0, c0 = min_ball_2d(V)
    best = (np.inf, None)
    for s in range(n_starts):
        th0 = rng.uniform(0, np.pi)
        x0 = np.array([c0[0], c0[1], th0, np.log(r0 * 1.01), np.log(r0 * rng.uniform(0.3, 1.0))])

        def f(x):
            return np.exp(2 * x[3]) + np.exp(2 * x[4])

        cons = {"type": "ineq", "fun": lambda x: 1 - (lambda q: q)(_ellipse_ok_vec(V, x))}
        res = minimize(
            f,
            x0,
            constraints=[{"type": "ineq", "fun": lambda x: 1 - _ellipse_vals(V, x)}],
            method="SLSQP",
            options={"ftol": 1e-14, "maxiter": 500},
        )
        if res.success and np.max(_ellipse_vals(V, res.x)) <= 1 + 1e-7 and res.fun < best[0]:
            best = (res.fun, res.x)
    return np.sqrt(best[0]), best[1]


def _ellipse_vals(V, x):
    c = x[:2]
    th = x[2]
    a = np.exp(x[3])
    b = np.exp(x[4])
    R = np.array([[np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)]])
    Q = (V - c) @ R.T
    return (Q[:, 0] / a) ** 2 + (Q[:, 1] / b) ** 2


def _ellipse_ok_vec(V, x):
    return np.max(_ellipse_vals(V, x))


def mve_2d(V, tol=1e-12):
    """Minimum-area enclosing ellipse (Loewner-John), Khachiyan's algorithm; returns F-norm."""
    P = np.asarray(V, float).T
    d, N = P.shape
    Q = np.vstack([P, np.ones(N)])
    u = np.ones(N) / N
    for _ in range(200000):
        X = Q @ np.diag(u) @ Q.T
        M = np.einsum("ij,ji->i", Q.T @ np.linalg.inv(X), Q)
        j = np.argmax(M)
        step = (M[j] - d - 1) / ((d + 1) * (M[j] - 1))
        new_u = (1 - step) * u
        new_u[j] += step
        if np.linalg.norm(new_u - u) < tol:
            u = new_u
            break
        u = new_u
    c = P @ u
    A = np.linalg.inv(P @ np.diag(u) @ P.T - np.outer(c, c)) / d
    semi = 1 / np.sqrt(np.linalg.eigvalsh(A))
    return np.sqrt(np.sum(semi**2)), semi


def mce_2d(V, n_starts=40, seed=1):
    """MCE (Freitas et al. as described by M&C p.220): a1 = R_MB, minimise a2.

    Repository/inferred choice: centre and orientation free.
    """
    V = np.asarray(V, float)
    R, c0 = min_ball_2d(V)
    rng = np.random.default_rng(seed)
    best = np.inf
    for s in range(n_starts):
        x0 = np.array([c0[0], c0[1], rng.uniform(0, np.pi), np.log(R * rng.uniform(0.2, 1.0))])
        f = lambda x: np.exp(2 * x[3])
        g = lambda x: 1 - _ellipse_vals(V, np.array([x[0], x[1], x[2], np.log(R), x[3]]))
        res = minimize(
            f,
            x0,
            constraints=[{"type": "ineq", "fun": g}],
            method="SLSQP",
            options={"ftol": 1e-14, "maxiter": 500},
        )
        if res.success and np.min(g(res.x)) >= -1e-7:
            best = min(best, np.exp(res.x[3]))
    best = min(best, R)  # the circle itself is always feasible
    return np.sqrt(R**2 + best**2), (R, best)


def box_half_widths(V, th):
    u = np.array([np.cos(th), np.sin(th)])
    w = np.array([-np.sin(th), np.cos(th)])
    pu = V @ u
    pw = V @ w
    return (pu.max() - pu.min()) / 2, (pw.max() - pw.min()) / 2


def mph_2d(V, n=200001):
    """Max over orientations of the F-norm of the minimum (bounding) rectangle."""
    th = np.linspace(0, np.pi / 2, n)
    best = (0, None)
    bestA = (0, None)
    for t in th:
        a, b = box_half_widths(V, t)
        F = np.hypot(a, b)
        if F > best[0]:
            best = (F, t)
        if a * b > bestA[0]:
            bestA = (a * b, t, F)
    return best, bestA  # MPH, MVPH (area-max, its F-norm)


def mphlc_2d(V):
    """MPHLC steps (1)-(4), p.221: side 1 along a longest chord, side 2 orthogonal (2D)."""
    L, _ = longest_chord(V)
    Fs = []
    for i, j in itertools.combinations(range(len(V)), 2):
        if abs(np.linalg.norm(V[i] - V[j]) - L) < 1e-9:
            d = V[j] - V[i]
            t = np.arctan2(d[1], d[0])
            a, b = box_half_widths(V, t)
            Fs.append(np.hypot(a, b))
    return max(Fs)


def mphcc_2d(V):
    """MPHCC: all 'container chords' as candidate directions, max F-norm (p.221).

    Inferred: for a convex polygon, a chord direction t is a container chord iff the
    width of the path in direction t equals the length of a chord parallel to t.  We test
    vertex-to-vertex chords plus directions normal to an edge (edge supports).
    """
    V = np.asarray(V, float)
    cands = []
    n = len(V)
    for i, j in itertools.combinations(range(n), 2):
        d = V[j] - V[i]
        t = np.arctan2(d[1], d[0])
        a, _ = box_half_widths(V, t)
        if abs(2 * a - np.linalg.norm(d)) < 1e-9:
            cands.append(t)
    for i in range(n):  # chords normal to an edge with edge support on both ends
        d = V[(i + 1) % n] - V[i]
        t = np.arctan2(d[1], d[0]) + np.pi / 2
        a, _ = box_half_widths(V, t)
        u = np.array([np.cos(t), np.sin(t)])
        # existence of a chord of length 2a parallel to u inside the polygon: check by sampling
        # (only used for rectangles here where sides are container chords)
        cands.append(t) if _chord_exists(V, u, 2 * a) else None
    return max(np.hypot(*box_half_widths(V, t)) for t in cands)


def _chord_exists(V, u, length, n=4001):
    w = np.array([-u[1], u[0]])
    # sample boundary points, find pair with difference parallel to u and length 'length'
    P = boundary_samples(V, n)
    pw = P @ w
    pu = P @ u
    for k in range(len(P)):
        m = np.abs(pw - pw[k]) < 1e-6
        if np.any(np.abs(pu[m] - pu[k]) >= length - 1e-6):
            return True
    return False


def boundary_samples(V, n):
    V = np.asarray(V, float)
    K = len(V)
    pts = []
    for i in range(K):
        A, B = V[i], V[(i + 1) % K]
        s = np.linspace(0, 1, n // K, endpoint=False)
        pts.append(A + s[:, None] * (B - A))
    return np.vstack(pts)


# ---------------------------------------------------------------- MOI (Eqs. 12-16)


def moi_polygon(V, closed=True):
    """Eqs. (12)-(16): perimeter centroid and Izz of a unit-mass wire; returns (range, Xc, Yc).

    Range = 2*sqrt(3*Izz) (Eq. 15).  Segments are the polygon sides (closing side if closed).
    """
    V = np.asarray(V, float)
    segs = [(V[i], V[(i + 1) % len(V)]) for i in range(len(V) if closed else len(V) - 1)]
    dp = np.array([np.linalg.norm(B - A) for A, B in segs])
    C = np.array([(A + B) / 2 for A, B in segs])
    psi = np.array([np.arctan2(*(B - A)[::-1]) for A, B in segs])
    p = dp.sum()
    Xc = (C[:, 0] * dp).sum() / p
    Yc = (C[:, 1] * dp).sum() / p
    IOXX = ((dp**2 / 12 * np.sin(psi) ** 2 + C[:, 1] ** 2) * dp).sum() / p
    IOYY = ((dp**2 / 12 * np.cos(psi) ** 2 + C[:, 0] ** 2) * dp).sum() / p
    IOXY = -((dp**2 / 12 * np.sin(psi) * np.cos(psi) + C[:, 0] * C[:, 1]) * dp).sum() / p
    IXX = IOXX - Yc**2
    IYY = IOYY - Xc**2
    IXY = IOXY + Xc * Yc  # Eq. (14)
    Izz = IXX + IYY
    return 2 * np.sqrt(3 * Izz), (Xc, Yc), IXY


def all_lambdas(V, closed=True):
    V = np.asarray(V, float)
    L, _ = longest_chord(V)
    R, _ = min_ball_2d(V)
    out = {"L": L, "MB": 2 * R / L}
    out["MCE"] = 2 * mce_2d(V)[0] / L
    out["MVE"] = 2 * mve_2d(V)[0] / L
    out["MFE"] = 2 * mfe_2d(V)[0] / L
    (Fm, _), (_, _, Fa) = mph_2d(V, n=20001)
    out["MPH"] = 2 * Fm / L
    out["MVPH"] = 2 * Fa / L
    out["MPHLC"] = 2 * mphlc_2d(V) / L
    out["MPHCC"] = 2 * mphcc_2d(V) / L
    out["MOI"] = moi_polygon(V, closed)[0] / L
    return out


def rect(A, B):
    return np.array([[A, B], [-A, B], [-A, -B], [A, -B]], float)


if __name__ == "__main__":
    np.set_printoptions(precision=4)
    s3 = np.sqrt(3)
    print("== Closed forms stated in Part I ==")
    tri = np.array([[0, 0], [1, 0], [0.5, s3 / 2]])
    lt = all_lambdas(tri)
    print("equilateral triangle:", {k: round(v, 4) for k, v in lt.items()})
    print(
        "  stated: MB 2/sqrt3=%.4f, MCE=MVE=MFE 2sqrt2/sqrt3=%.4f, MPH 0.5+sqrt3/2=%.4f"
        % (2 / s3, 2 * np.sqrt(2) / s3, 0.5 + s3 / 2)
    )
    sq = rect(1, 1)
    print(
        "square:",
        {k: round(v, 4) for k, v in all_lambdas(sq).items()},
        " stated: MFE=MPH=sqrt2 (upper bound), MB=1",
    )
    seg = np.array([[0, 0], [1, 0]])
    print(
        "segment MOI (open, traversed once):",
        moi_polygon(seg, closed=False)[0],
        " closed (back and forth):",
        moi_polygon(seg, closed=True)[0],
        " stated: L=1",
    )
    th = np.linspace(0, 2 * np.pi, 2000, endpoint=False)
    circ = np.c_[np.cos(th), np.sin(th)]
    print("circle (2000-gon) MOI lambda:", moi_polygon(circ)[0] / 2, "(not stated in paper)")
    print("circle MB lambda:", 2 * min_ball_2d(circ[::40])[0] / longest_chord(circ[::40])[0])

    print("\n== Fig. 5 rectangle: aspect ratio not stated; infer from lambda_MPH = 1.295 ==")
    # closed form inferred: MPH = MFE = MOI = (A+B)/sqrt(A^2+B^2)
    r = brentq(lambda r: (1 + r) / np.sqrt(1 + r * r) - 1.295, 1e-6, 1)
    print("inferred B/A =", r)
    for rr in (r, 0.38, 0.40):
        V = rect(1, rr)
        print("B/A=%.4f" % rr, {k: round(v, 4) for k, v in all_lambdas(V).items()})
    print(
        "stated Fig.5: MB 1.0, MCE 1.414, MVE 1.413, MFE 1.295, MPH=MVPH 1.295,"
        " MPHLC=MPHCC 1.207, MinPH=MinVPH 1.0, MOI 1.295"
    )
    # MPHLC closed form for rectangle: a1 = L/2, a2 = half-width normal to the diagonal
    A, B = 1, r
    a2 = 2 * A * B / np.hypot(A, B)
    print(
        "MPHLC closed form (A=1,B=r): 2*sqrt((L/2)^2+a2^2)/L =",
        np.hypot(np.hypot(A, B), a2) / np.hypot(A, B),
    )
    rr = brentq(
        lambda q: np.hypot(np.hypot(1, q), 2 * q / np.hypot(1, q)) / np.hypot(1, q) - 1.207, 1e-6, 1
    )
    print("B/A that gives MPHLC=1.207 exactly:", rr, "-> MPH there:", (1 + rr) / np.hypot(1, rr))

    print("\n== Fig. 7 cross/star paths (MOI of the whole block, Cases 1-4) ==")
    cross = [np.array([[-1, 0], [1, 0]]), np.array([[0, -1], [0, 1]])]
    # whole block as wire: each arm traversed back and forth
    pts = np.array([[0, 0], [1, 0], [0, 0], [-1, 0], [0, 0], [0, 1], [0, 0], [0, -1]], float)
    print(
        "cross wire MOI lambda:",
        moi_polygon(pts)[0] / longest_chord(pts)[0],
        " stated: lambda_MOI = 1 for Cases 0-5;  MPH lambda:",
        2 * mph_2d(pts, 2001)[0][0] / longest_chord(pts)[0],
        "stated sqrt2",
    )
