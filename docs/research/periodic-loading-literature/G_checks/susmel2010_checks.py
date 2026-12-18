"""Checks of Susmel 2010 (IJF 32:1875-1883), the Maximum Variance Method (MVM).

1. Eq. (13) d-vector against d = [nx qx, ny qy, nz qz, nx qy+ny qx, ...] of Eq. (11) with
   n, q of Eqs. (6)-(7); tau_q = d . s equals q . sigma . n (Eq. 9).
2. Appendix A derivatives against central finite differences.
3. Eq. (15) matrix: printed (6,5) entry C_xy,yz instead of C_xz,yz -> show the effect.
4. Single harmonic (random 3D tensor): sqrt(2 Var_max) (Eq. 20) and the MV plane against the
   repository rule mcc_harmonic (= half longest chord, major semi-axis), searched over planes.
5. Eq. (21) (ellipse variant) against the repository rss rule on one harmonic.
Run with the repository venv: .venv/bin/python susmel2010_checks.py
"""

import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, "/home/user/multiaxial-fatigue/src")
from multifat.models.utils.shear_amplitude import shear_amplitude  # noqa: E402

rng = np.random.default_rng(20101875)


def n_a_b(phi, th):
    n = np.array([np.sin(th) * np.cos(phi), np.sin(th) * np.sin(phi), np.cos(th)])
    a = np.array([np.sin(phi), -np.cos(phi), 0.0])
    b = np.array([np.cos(th) * np.cos(phi), np.cos(th) * np.sin(phi), -np.sin(th)])
    return n, a, b


def q_vec(phi, th, al):  # Eq. (7)
    return np.array(
        [
            np.cos(al) * np.sin(phi) + np.sin(al) * np.cos(th) * np.cos(phi),
            -np.cos(al) * np.cos(phi) + np.sin(al) * np.cos(th) * np.sin(phi),
            -np.sin(al) * np.sin(th),
        ]
    )


def d_eq11(phi, th, al):
    n, _, _ = n_a_b(phi, th)
    q = q_vec(phi, th, al)
    return np.array(
        [
            n[0] * q[0],
            n[1] * q[1],
            n[2] * q[2],
            n[0] * q[1] + n[1] * q[0],
            n[0] * q[2] + n[2] * q[0],
            n[1] * q[2] + n[2] * q[1],
        ]
    )


def d_eq13(p, t, a):  # Eq. (13) as printed (signs read from the page image)
    s, c = np.sin, np.cos
    return np.array(
        [
            0.5 * (s(t) * s(2 * p) * c(a) + s(a) * s(2 * t) * c(p) ** 2),
            0.5 * (-s(t) * s(2 * p) * c(a) + s(a) * s(2 * t) * s(p) ** 2),
            -0.5 * s(a) * s(2 * t),
            0.5 * s(a) * s(2 * p) * s(2 * t) - c(a) * c(2 * p) * s(t),
            s(a) * c(p) * c(2 * t) + c(a) * s(p) * c(t),
            s(a) * s(p) * c(2 * t) - c(a) * c(p) * c(t),
        ]
    )


def dd_appendix(p, t, a):
    """Appendix A derivatives (printed), returns (d/dalpha, d/dtheta, d/dphi) arrays."""
    s, c = np.sin, np.cos
    da = np.array(
        [
            0.5 * (-s(t) * s(2 * p) * s(a) + c(a) * s(2 * t) * c(p) ** 2),
            0.5 * (s(t) * s(2 * p) * s(a) + c(a) * s(2 * t) * s(p) ** 2),
            -0.5 * c(a) * s(2 * t),
            0.5 * c(a) * s(2 * p) * s(2 * t) + s(a) * c(2 * p) * s(t),
            c(a) * c(p) * c(2 * t) - s(a) * s(p) * c(t),
            c(a) * s(p) * c(2 * t) + s(a) * c(p) * c(t),
        ]
    )
    dt = np.array(
        [
            0.5 * (c(t) * s(2 * p) * c(a) + 2 * s(a) * c(2 * t) * c(p) ** 2),
            0.5 * (-c(t) * s(2 * p) * c(a) + 2 * s(a) * c(2 * t) * s(p) ** 2),
            -s(a) * c(2 * t),
            s(a) * s(2 * p) * c(2 * t) - c(a) * c(2 * p) * c(t),
            -2 * s(a) * c(p) * s(2 * t) - c(a) * s(p) * s(t),
            -2 * s(a) * s(p) * s(2 * t) + c(a) * c(p) * s(t),
        ]
    )
    dp = np.array(
        [
            0.5 * (2 * s(t) * c(2 * p) * c(a) - 2 * s(a) * s(2 * t) * c(p) * s(p)),
            0.5 * (-2 * s(t) * c(2 * p) * c(a) + 2 * s(a) * s(2 * t) * s(p) * c(p)),
            0.0,
            s(a) * c(2 * p) * s(2 * t) + 2 * c(a) * s(2 * p) * s(t),
            -s(a) * s(p) * c(2 * t) + c(a) * c(p) * c(t),
            s(a) * c(p) * c(2 * t) + c(a) * s(p) * c(t),
        ]
    )
    return da, dt, dp


def check_d_and_derivatives():
    worst_d, worst_tau, worst_der = 0.0, 0.0, 0.0
    for _ in range(2000):
        p, t, a = rng.uniform(0, np.pi, 3)
        d13, d11 = d_eq13(p, t, a), d_eq11(p, t, a)
        worst_d = max(worst_d, np.max(np.abs(d13 - d11)))
        S = rng.normal(size=(3, 3))
        S = S + S.T
        svec = np.array([S[0, 0], S[1, 1], S[2, 2], S[0, 1], S[0, 2], S[1, 2]])
        n, _, _ = n_a_b(p, t)
        q = q_vec(p, t, a)
        worst_tau = max(worst_tau, abs(d13 @ svec - q @ S @ n))
        h = 1e-6
        da, dt, dp = dd_appendix(p, t, a)
        fd_a = (d_eq13(p, t, a + h) - d_eq13(p, t, a - h)) / (2 * h)
        fd_t = (d_eq13(p, t + h, a) - d_eq13(p, t - h, a)) / (2 * h)
        fd_p = (d_eq13(p + h, t, a) - d_eq13(p - h, t, a)) / (2 * h)
        worst_der = max(
            worst_der,
            np.max(np.abs(da - fd_a)),
            np.max(np.abs(dt - fd_t)),
            np.max(np.abs(dp - fd_p)),
        )
    print(
        "1. max |Eq13 - Eq11 d| =",
        f"{worst_d:.2e}",
        "; max |d.s - q.sigma.n| =",
        f"{worst_tau:.2e}",
    )
    print("2. max |Appendix A derivative - finite difference| =", f"{worst_der:.2e}")


def harmonic_cov(S_sin, S_cos):
    """Covariance matrix (Eq. 15) of s(t) = S_m + S_sin sin wt + S_cos cos wt (time average)."""
    A = np.array([S_sin[0, 0], S_sin[1, 1], S_sin[2, 2], S_sin[0, 1], S_sin[0, 2], S_sin[1, 2]])
    B = np.array([S_cos[0, 0], S_cos[1, 1], S_cos[2, 2], S_cos[0, 1], S_cos[0, 2], S_cos[1, 2]])
    return 0.5 * (np.outer(A, A) + np.outer(B, B))


def mv_search(C, n_grid=24):
    """Grid (step 180/n_grid deg) then local maximisation of d^T C d over (phi, theta, alpha)."""
    g = np.linspace(0, np.pi, n_grid, endpoint=False)
    best = []
    for p in g:
        for t in g:
            for a in g:
                d = d_eq13(p, t, a)
                best.append((d @ C @ d, p, t, a))
    best.sort(reverse=True)
    out = []
    for v0, p, t, a in best[:40]:
        r = minimize(lambda x: -(d_eq13(*x) @ C @ d_eq13(*x)), [p, t, a], method="BFGS")
        out.append((-r.fun, r.x))
    out.sort(key=lambda z: -z[0])
    return out[0]


def max_plane_rule(S_sin, S_cos, rule, n_grid=60):
    """Max over planes of the repository harmonic rule (mcc_harmonic or rss), with refinement."""

    def amp(x):
        n, a, b = n_a_b(*x)
        sv = np.array([a @ S_sin @ n, b @ S_sin @ n])
        cv = np.array([a @ S_cos @ n, b @ S_cos @ n])
        return shear_amplitude(sv, cv, algorithm=rule)

    g = np.linspace(0, np.pi, n_grid, endpoint=False)
    cands = sorted(((amp((p, t)), p, t) for p in g for t in g), reverse=True)[:20]
    best = max(
        (
            (-r.fun, r.x)
            for r in (
                minimize(
                    lambda x: -amp(x),
                    [p, t],
                    method="Nelder-Mead",
                    options={"xatol": 1e-10, "fatol": 1e-12},
                )
                for _, p, t in cands
            )
        ),
        key=lambda z: z[0],
    )
    return best


def check_harmonic():
    worst_mcc, worst_rss, worst_plane = 0.0, 0.0, 0.0
    for k in range(25):
        S_sin = rng.normal(size=(3, 3)) * 100
        S_sin = S_sin + S_sin.T
        S_cos = rng.normal(size=(3, 3)) * 100
        S_cos = S_cos + S_cos.T
        C = harmonic_cov(S_sin, S_cos)
        vmax, x = mv_search(C)
        tau_mv = np.sqrt(2 * vmax)
        a_mcc, xp = max_plane_rule(S_sin, S_cos, "mcc_harmonic")
        worst_mcc = max(worst_mcc, abs(tau_mv - a_mcc) / a_mcc)
        # MV plane normal vs best mcc plane normal (or its conjugate q)
        n_mv, _, _ = n_a_b(x[0], x[1])
        q_mv = q_vec(*x)
        n_cl, _, _ = n_a_b(*xp)
        ang = min(
            np.degrees(np.arccos(min(1, abs(n_mv @ n_cl)))),
            np.degrees(np.arccos(min(1, abs(q_mv @ n_cl)))),
        )
        worst_plane = max(worst_plane, ang)

        # Eq. (21): 2 max over planes of [Var(alpha) + Var(alpha+90)] vs rss over planes
        def ell(xx):
            p, t = xx
            d1, d2 = d_eq13(p, t, 0.0), d_eq13(p, t, np.pi / 2)
            return np.sqrt(2 * (d1 @ C @ d1 + d2 @ C @ d2))

        g = np.linspace(0, np.pi, 60, endpoint=False)
        cands = sorted(((ell((p, t)), p, t) for p in g for t in g), reverse=True)[:20]
        e21 = max(
            -minimize(
                lambda z: -ell(z),
                [p, t],
                method="Nelder-Mead",
                options={"xatol": 1e-10, "fatol": 1e-12},
            ).fun
            for _, p, t in cands
        )
        a_rss, _ = max_plane_rule(S_sin, S_cos, "rss")
        worst_rss = max(worst_rss, abs(e21 - a_rss) / a_rss)
    print(
        "4. single harmonic, 25 random 3D tensors: max rel |sqrt(2 Var_max) - max_planes mcc_harmonic| =",
        f"{worst_mcc:.2e}",
        "; max angle between MV plane (or its conjugate) and max-mcc plane =",
        f"{worst_plane:.3f} deg",
    )
    print("5. Eq. (21) vs max_planes rss: max rel diff =", f"{worst_rss:.2e}")


def check_c_misprint():
    S_sin = rng.normal(size=(3, 3)) * 100
    S_sin = S_sin + S_sin.T
    S_cos = rng.normal(size=(3, 3)) * 100
    S_cos = S_cos + S_cos.T
    C = harmonic_cov(S_sin, S_cos)
    Cp = C.copy()
    Cp[5, 4] = C[3, 5]  # printed: row 6, column 5 = C_xy,yz
    v, x = mv_search(C)
    vp, xpp = mv_search(Cp)
    print(
        "3. Eq. (15) as printed (non-symmetric, (6,5)=C_xy,yz): sqrt(2Var_max)",
        f"{np.sqrt(2 * vp):.3f} vs symmetric {np.sqrt(2 * v):.3f}",
    )


if __name__ == "__main__":
    check_d_and_derivatives()
    check_c_misprint()
    check_harmonic()
