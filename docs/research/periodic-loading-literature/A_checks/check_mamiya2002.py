"""Recompute the 'our model' error index of Mamiya & Araujo (2002) Tables 1-5 (and Crossland).

The paper does not state how kappa and lambda were calibrated. The calibration below is an
[INFERRED] hypothesis (Crossland-type: lambda from fully reversed torsion, kappa from fully
reversed bending), tested against the printed indices. tau_eq is used in sqrt(J2) units
(Eq. 28 divided by sqrt 2): the index I of Eq. (29) is invariant to that scaling when kappa and
lambda are calibrated consistently.
For one harmonic with zero-mean-centred dev path, a_i = max_t |x_i(t) - centre_i| = sqrt(p_i^2+q_i^2).
"""

import math

import numpy as np


def dev(T):
    return T - np.trace(T) / 3 * np.eye(3)


def tensors(sx_m, sx_a, sy_m, sy_a, t_m, t_a, beta_y, gamma_t):
    """sx = sx_m + sx_a sin wt ; sy = sy_m + sy_a sin(wt - beta) ; txy = t_m + t_a sin(wt - gamma)."""
    M = np.zeros((3, 3))
    S = np.zeros((3, 3))
    C = np.zeros((3, 3))
    M[0, 0], M[1, 1], M[0, 1] = sx_m, sy_m, t_m
    M[1, 0] = M[0, 1]
    for (i, j), amp, ph in (((0, 0), sx_a, 0.0), ((1, 1), sy_a, beta_y), ((0, 1), t_a, gamma_t)):
        S[i, j] += amp * math.cos(ph)
        C[i, j] += -amp * math.sin(ph)
        if i != j:
            S[j, i], C[j, i] = S[i, j], C[i, j]
    return M, S, C


def quantities(M, S, C):
    ds, dc = dev(S), dev(C)
    gss, gcc, gsc = 0.5 * np.sum(ds * ds), 0.5 * np.sum(dc * dc), 0.5 * np.sum(ds * dc)
    mce = math.sqrt(gss + gcc)  # = MA2002 Eq.(28)/sqrt2 for one harmonic
    mcc = math.sqrt(0.5 * (gss + gcc + math.hypot(gss - gcc, 2 * gsc)))
    pm = np.trace(M) / 3 + math.hypot(np.trace(S), np.trace(C)) / 3
    return mce, mcc, pm


def index(teq, pmax, f, t):
    lam = t
    kap = 3 * (t - f / math.sqrt(3)) / f
    return 100 * (teq + kap * pmax - lam) / lam


tables = {
    # name: (f-1, t-1, rows[(sa, sm, ta, tm, beta, Icrossland, I_ours)])
    "T1 hard steel": (
        313.9,
        196.2,
        [
            (138.1, 0, 167.1, 0, 0, -2.28, -2.28),
            (140.4, 0, 169.9, 0, 30, -2.63, -0.81),
            (145.7, 0, 176.3, 0, 60, -4.52, 2.93),
            (150.2, 0, 181.7, 0, 90, -3.74, 6.27),
            (245.3, 0, 122.6, 0, 0, 1.45, 1.44),
            (249.7, 0, 124.8, 0, 30, -1.26, 3.17),
            (252.4, 0, 126.2, 0, 60, -8.35, 4.30),
            (258.0, 0, 129.0, 0, 90, -17.81, 6.70),
            (299.1, 0, 62.8, 0, 0, 0.92, 0.92),
            (304.5, 0, 63.9, 0, 90, -2.99, 2.74),
        ],
    ),
    "T2 34Cr4": (
        410.0,
        256.0,
        [
            (314, 0, 157, 0, 0, -0.51, -0.55),
            (315, 0, 158, 0, 60, -12.3, -0.19),
            (316, 0, 158, 0, 90, -22.7, 0.08),
            (315, 0, 158, 0, 120, -5.1, -0.19),
            (224, 0, 224, 0, 90, -8.38, 5.15),
            (380, 0, 95, 0, 90, -7.32, 0.37),
            (316, 0, 158, 158, 0, 0.54, 0.08),
            (314, 0, 157, 157, 60, -12.3, -0.64),
            (315, 0, 158, 158, 90, -21.78, -0.11),
            (279, 279, 140, 0, 0, -6.38, -6.38),
            (284, 284, 142, 0, 90, -25.52, -4.83),
            (212, 212, 212, 0, 90, -9.4, 3.41),
        ],
    ),
    "T3 42CrMo4": (
        398.0,
        260.0,
        [
            (328, 0, 157, 0, 0, 4.2, 4.19),
            (286, 0, 137, 0, 90, -28.1, -9.13),
            (233, 0, 224, 0, 0, 7.3, 7.30),
            (213, 0, 205, 0, 90, -14.6, -1.84),
            (266, 0, 128, 128, 0, -15.0, -15.34),
            (283, 0, 136, 136, 90, -28.9, -9.97),
            (333, 0, 160, 160, 180, 5.9, 5.93),
            (280, 280, 134, 0, 0, -2.9, -2.89),
            (271, 271, 130, 0, 90, -24.0, -5.94),
        ],
    ),
    "T4 30NCD16": (
        660.0,
        410.0,
        [
            (485, 0, 280, 0, 0, 1.8, 1.77),
            (480, 0, 277, 0, 90, -27.3, 0.7),
            (480, 300, 277, 0, 0, 3.9, 3.91),
            (480, 300, 277, 0, 45, -7.8, 3.91),
            (470, 300, 270, 0, 60, -14.6, 1.50),
            (473, 300, 273, 0, 90, -25.1, 2.45),
            (590, 300, 148, 0, 0, 0.1, 0.11),
            (565, 300, 141, 0, 45, -8.7, -4.07),
            (540, 300, 135, 0, 90, -15.0, -8.15),
            (211, 300, 365, 0, 0, -0.7, -0.68),
        ],
    ),
}

worst = 0.0
for name, (f, t, rows) in tables.items():
    print(f"== {name} (f-1={f}, t-1={t})")
    for sa, sm, ta, tm, beta, Ia, Iours in rows:
        M, S, C = tensors(sm, sa, 0, 0, tm, ta, 0, math.radians(beta))
        mce, mcc, pm = quantities(M, S, C)
        i_ours, i_cr = index(mce, pm, f, t), index(mcc, pm, f, t)
        worst = max(worst, abs(i_ours - Iours))
        print(
            f" sa={sa:6.1f} sm={sm:5.1f} ta={ta:6.1f} tm={tm:5.1f} b={beta:3d} | ours {i_ours:7.2f} "
            f"(paper {Iours:7.2f}, d={i_ours-Iours:+.2f}) | Crossland-MCC {i_cr:7.2f} (paper {Ia:7.2f}, d={i_cr-Ia:+.2f})"
        )
print("max |d| ours, Tables 1-4:", round(worst, 3))

print("== T5 25CrMo4 (f-1=361, t-1=228), triaxial: try phase conventions")
rows5 = [  # sxa sxm sya sym beta ta gamma Ia Iours
    (261, 340, 261, 170, 0, 0, 0, -9.36, -9.36),
    (275, 340, 275, 170, 60, 0, 0, -16.26, 8.54),
    (240, 340, 240, 170, 90, 0, 0, -5.367, 6.01),
    (196, 340, 196, 170, 180, 0, 0, -1.9, -1.91),
    (220, 340, 0, 170, 0, 110, 60, -18.5, -9.01),
    (233, 340, 0, 170, 0, 117, 90, -23.33, -4.13),
    (155, 340, 0, 170, 0, 155, 60, -12.89, -5.81),
    (159, 340, 0, 170, 0, 159, 90, -14.35, -3.56),
]
for r in rows5:
    sxa, sxm, sya, sym, beta, ta, gam, Ia, Io = r
    M, S, C = tensors(sxm, sxa, sym, sya, 0, ta, math.radians(beta), math.radians(gam))
    mce, mcc, pm = quantities(M, S, C)
    print(
        f" {r[:7]} ours {index(mce, pm, 361, 228):7.2f} (paper {Io}) | Crossland {index(mcc, pm, 361, 228):7.2f} (paper {Ia})"
    )
