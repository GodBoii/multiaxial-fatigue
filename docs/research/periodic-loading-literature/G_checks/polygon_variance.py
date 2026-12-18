"""Maximum-variance quantities on a periodic piecewise-linear (polygonal) stress path.

[INFERRED] For a segment k from vertex x_k (time t_k) to x_{k+1} (time t_{k+1}), h_k = t_{k+1}-t_k,
x linear in t, the exact integrals are
    int x dt        = h_k (x_k + x_{k+1}) / 2
    int x y dt      = h_k (2 x_k y_k + x_k y_{k+1} + x_{k+1} y_k + 2 x_{k+1} y_{k+1}) / 6
so mean = sum/T and Cov[x, y] = E[xy] - E[x] E[y] (Susmel 2010 Eqs. 2-4) are closed form.

Checks:
  A. closed form vs dense trapezoidal sampling (random polygons, random times);
  B. Gates-type triangle and Kim-type triangular-wave paths: MV amplitude sqrt(2 Var_max) vs
     max-over-planes half longest chord and MCC radius (vertex rules);
  C. same vertices, different vertex times -> different MV plane / amplitude.
Run with the repository venv.
"""

import itertools

import numpy as np
from scipy.optimize import minimize

from susmel2010_checks import d_eq13, n_a_b, q_vec

rng = np.random.default_rng(37241)
VOIGT = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]


def to6(S):
    return np.array([S[i, j] for i, j in VOIGT])


def closed_form_cov(X, t):
    """X: (K, m) vertex values, closed path (X[K] = X[0]); t: (K+1,) vertex times, t[K] = period."""
    Xc = np.vstack([X, X[:1]])
    h = np.diff(t)
    T = t[-1] - t[0]
    mean = (h[:, None] * (Xc[:-1] + Xc[1:]) / 2).sum(0) / T
    a, b = Xc[:-1], Xc[1:]
    Exy = (
        h[:, None, None]
        * (
            2 * a[:, :, None] * a[:, None, :]
            + a[:, :, None] * b[:, None, :]
            + b[:, :, None] * a[:, None, :]
            + 2 * b[:, :, None] * b[:, None, :]
        )
        / 6
    ).sum(0) / T
    return mean, Exy - np.outer(mean, mean)


def sampled_cov(X, t, n=200001):
    Xc = np.vstack([X, X[:1]])
    ts = np.linspace(t[0], t[-1], n)
    xs = np.stack([np.interp(ts, t, Xc[:, j]) for j in range(X.shape[1])], 1)
    w = np.full(n, ts[1] - ts[0])
    w[0] = w[-1] = w[0] / 2
    T = t[-1] - t[0]
    m = (w[:, None] * xs).sum(0) / T
    dx = xs - m
    return m, (w[:, None, None] * dx[:, :, None] * dx[:, None, :]).sum(0) / T


def check_A():
    worst = 0.0
    for _ in range(20):
        K = rng.integers(3, 9)
        X = rng.normal(size=(K, 6)) * 100
        t = np.concatenate([[0.0], np.cumsum(rng.uniform(0.1, 2.0, K))])
        m1, C1 = closed_form_cov(X, t)
        m2, C2 = sampled_cov(X, t)
        worst = max(
            worst, np.max(np.abs(C1 - C2)) / np.max(np.abs(C1)), np.max(np.abs(m1 - m2)) / 100
        )
    print("A. closed form vs dense sampling (2e5 pts): max rel diff =", f"{worst:.1e}")


def mv(C, n_grid=18):
    g = np.linspace(0, np.pi, n_grid, endpoint=False)
    cands = sorted(
        ((d_eq13(p, t, a) @ C @ d_eq13(p, t, a), p, t, a) for p in g for t in g for a in g),
        reverse=True,
    )[:30]
    best = max(
        (
            (-r.fun, r.x)
            for r in (
                minimize(lambda x: -(d_eq13(*x) @ C @ d_eq13(*x)), [p, t, a], method="BFGS")
                for _, p, t, a in cands
            )
        ),
        key=lambda z: z[0],
    )
    return best


def mcc_radius(P):
    """Minimum enclosing circle radius of 2D points (brute force over pairs and triples)."""
    best = np.inf
    pts = list(P)
    for i, j in itertools.combinations(range(len(pts)), 2):
        c = (pts[i] + pts[j]) / 2
        r = np.linalg.norm(pts[i] - c)
        if np.all(np.linalg.norm(P - c, axis=1) <= r + 1e-9):
            best = min(best, r)
    for i, j, k in itertools.combinations(range(len(pts)), 3):
        A, B, Cc = pts[i], pts[j], pts[k]
        d = 2 * (A[0] * (B[1] - Cc[1]) + B[0] * (Cc[1] - A[1]) + Cc[0] * (A[1] - B[1]))
        if abs(d) < 1e-12:
            continue
        ux = ((A @ A) * (B[1] - Cc[1]) + (B @ B) * (Cc[1] - A[1]) + (Cc @ Cc) * (A[1] - B[1])) / d
        uy = ((A @ A) * (Cc[0] - B[0]) + (B @ B) * (A[0] - Cc[0]) + (Cc @ Cc) * (B[0] - A[0])) / d
        c = np.array([ux, uy])
        r = np.linalg.norm(A - c)
        if np.all(np.linalg.norm(P - c, axis=1) <= r + 1e-9):
            best = min(best, r)
    return best


def plane_shear_vertices(Ss, x):
    n, a, b = n_a_b(*x)
    return np.array([[a @ S @ n, b @ S @ n] for S in Ss])


def max_over_planes(Ss, f, n_grid=72):
    g = np.linspace(0, np.pi, n_grid, endpoint=False)
    cands = sorted(
        ((f(plane_shear_vertices(Ss, (p, t))), p, t) for p in g for t in g), reverse=True
    )[:15]
    return max(
        -minimize(
            lambda x: -f(plane_shear_vertices(Ss, x)),
            [p, t],
            method="Nelder-Mead",
            options={"xatol": 1e-9, "fatol": 1e-12},
        ).fun
        for _, p, t in cands
    )


def half_chord(P):
    return max(np.linalg.norm(P[i] - P[j]) for i, j in itertools.combinations(range(len(P)), 2)) / 2


def tensors(sig, tau):
    out = []
    for s, ta in zip(sig, tau):
        S = np.zeros((3, 3))
        S[0, 0] = s
        S[0, 1] = S[1, 0] = ta
        out.append(S)
    return out


def report(name, sig, tau, times):
    Ss = tensors(sig, tau)
    X = np.array([to6(S) for S in Ss])
    m, C = closed_form_cov(X, np.asarray(times, float))
    v, x = mv(C)
    n, _, _ = n_a_b(x[0], x[1])
    q = q_vec(*x)
    chord = max_over_planes(Ss, half_chord)
    mcc = max_over_planes(Ss, mcc_radius)
    print(
        f"   {name:42s} sqrt(2Var_max) = {np.sqrt(2 * v):7.3f}   max half chord = {chord:7.3f}   max MCC = {mcc:7.3f}"
        f"   MV n = {np.round(n, 3)}, q = {np.round(q, 3)}"
    )


def check_B_C():
    print("B. polygon paths (sigma_xx, tau_xy), sigma_a = 100:")
    for k in (0.5, 1.0, 2.0):
        ta = 100 * k
        # Gates-type triangle (-sa,0) -> (sa,ta) -> (sa,-ta): equal thirds of the period [INFERRED timing]
        report(
            f"triangle tau_a/sigma_a={k}, equal thirds",
            [-100, 100, 100],
            [0, ta, -ta],
            [0, 1, 2, 3],
        )
    # Kim-type: both channels triangular waves, tau lags by a quarter period -> diamond path
    report(
        "tri waves, 90 deg (diamond), tau_a=100",
        [100, 0, -100, 0],
        [0, 100, 0, -100],
        [0, 1, 2, 3, 4],
    )
    report("tri waves, 0 deg (segment), tau_a=100", [100, -100], [100, -100], [0, 1, 2])
    print("C. same Gates triangle (k=1), vertex times changed:")
    for times in ([0, 1, 2, 3], [0, 2, 2.5, 3], [0, 0.5, 2.5, 3]):
        report(f"times {times}", [-100, 100, 100], [0, 100, -100], times)


if __name__ == "__main__":
    check_A()
    check_B_C()
