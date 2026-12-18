"""Reproduce Susmel & Tovo 2011 (FFEMS 34:1053) Table 6 HCF VA checks.

Eq. (23)-(28), p.1063-1064: tau~_a = (max-min)/2 of tau_MV(t), sigma~_n,a/m from max/min of
sigma_n(t); rho~ = (m sigma~_n,m + sigma~_n,a)/tau~_a capped at rho_lim = tau0/(2 tau0 - sigma0);
tau~_a,eq = tau~_a + (tau0 - sigma0/2) rho~. Error = (tau~_a,eq - tau0)/tau0.
Part A: arithmetic check using the tabulated tau~_a, sigma~_n,a, sigma~_n,m (Table 5/6).
Part B: full MVM reconstruction for tests with explicit sinusoidal inputs.
"""

import numpy as np

mat = {  # Table 5, p.1070: sigma0, tau0, rho_lim(tab), m
    "25CrMo4": (340, 228, 1.97, 1.00),
    "39NiCrMo3": (367.5, 265, 1.63, 1.00),
    "34Cr4a": (415, 259, 2.51, 0.36),
    "34Cr4b": (343, 204, 3.14, 0.36),
    "GGG60": (275, 249, 1.12, 1.00),
    "St35": (230, 130, 4.33, 0.29),
    "30NCD16": (585, 405, 1.80, 1.00),
}
# Table 6, p.1071: id, mat, tau~a, sig~na, sig~nm, rho(tab), taueq(tab), err(tab)
T6 = [
    (1, "25CrMo4", 137.1, 237.5, 0, 1.732, 237.6, 4.2),
    (2, "25CrMo4", 130.2, 245, 0, 1.881, 239.3, 5.0),
    (3, "25CrMo4", 143.9, 269.7, 0, 1.874, 252.6, 10.8),
    (4, "25CrMo4", 132.3, 230.9, 0, 1.746, 233.6, 2.4),
    (5, "25CrMo4", 137.52, 202.45, 0, 1.472, 222.9, -2.2),
    (6, "25CrMo4", 158.43, 143.04, 0, 0.903, 210.8, -7.5),
    (7, "39NiCrMo3", 150, 259.5, 0, 1.730, 290.6, 9.6),
    (8, "39NiCrMo3", 153.6, 266, 0, 1.732, 294.3, 11.1),
    (9, "34Cr4a", 132, 263, 0, 1.992, 234.6, -9.4),
    (10, "GGG60", 121.47, 210.4, 0, 1.732, 246.0, -1.2),
    (11, "GGG60", 93, 185, 0, 1.989, 217.5, -12.7),
    (12, "30NCD16", 285, 285, 0, 1.000, 397.5, -1.9),
    (13, "30NCD16", 290, 290, 0, 1.000, 402.5, -0.6),
    (14, "34Cr4b", 176.01, 176.01, 244, 1.499, 224.7, 10.2),
    (15, "St35", 114.4, 114.4, 143, 1.362, 134.8, 3.7),
    (16, "St35", 123.21, 123.21, 154, 1.362, 143.6, 10.5),
]

print("Part A: Eq.(26)-(28) from tabulated plane quantities")
print("id mat     rho_lim(calc/tab) rho(calc/tab) [capped]  taueq(calc/tab)  err(calc/tab)")
for i, mname, ta, sa, sm, rt, qt, et in T6:
    s0, t0, rl_tab, m = mat[mname]
    rl = t0 / (2 * t0 - s0)
    rho = (m * sm + sa) / ta
    rho_c = min(rho, rl)
    q = ta + (t0 - s0 / 2) * rho_c
    e = 100 * (q - t0) / t0
    print(
        f"{i:2d} {mname:8s} {rl:6.3f}/{rl_tab:5.2f}  {rho:6.3f}/{rt:5.3f} [{rho_c:5.3f}]  {q:7.1f}/{qt:6.1f}  {e:6.1f}/{et:6.1f}"
    )


# Part B: MVM on sinusoidal block. sigma_x = a sin(w t), sigma_y = b sin(Lambda w t - d_xy),
# tau_xy = c sin(w t/lam - d_xxy) with lam = f_x/f_xy  (nomenclature p.1054).
def history(sxa, sxm, sya, sym, dxy, Lam, txa, txm, dxxy, lam, n=20000):
    # common period: frequencies f_x=1, f_y=Lam, f_xy=1/lam; choose T = lcm-period numerically
    fx = 1.0
    fy = Lam if Lam else 1.0
    fxy = 1.0 / lam if lam else 1.0
    from fractions import Fraction

    fr = [Fraction(f).limit_denominator(100) for f in (fx, fy, fxy)]
    import math

    den = math.lcm(*[f.denominator for f in fr])
    nums = [int(f * den) for f in fr]
    g = math.gcd(*nums)
    f0 = Fraction(g, den)  # fundamental
    T = float(1 / f0)
    t = np.linspace(0, T, n, endpoint=False)
    sx = sxm + sxa * np.sin(2 * np.pi * fx * t)
    sy = sym + sya * np.sin(2 * np.pi * fy * t - np.radians(dxy))
    txy = txm + txa * np.sin(2 * np.pi * fxy * t - np.radians(dxxy))
    S = np.zeros((n, 3, 3))
    S[:, 0, 0] = sx
    S[:, 1, 1] = sy
    S[:, 0, 1] = S[:, 1, 0] = txy
    return S


def nd(th, ph, ps):
    n = np.array([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)])
    a = np.array([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.sin(th)])
    b = np.array([-np.sin(ph), np.cos(ph), 0.0])
    return n, np.cos(ps) * a + np.sin(ps) * b


def mvm(S, m, step_deg=2.5, tol=1e-9):
    """Vectorised MVM: variance of tau_d=d^T S n from the component covariance (Eq. 12), grid
    over (theta, phi, psi); ties (relative tol) resolved to the largest rho (p.1060)."""
    g = np.radians(np.arange(0, 180 + 1e-9, step_deg))
    th, ph, ps = np.meshgrid(g[g <= np.pi / 2 + 1e-12], g, g, indexing="ij")
    th, ph, ps = th.ravel(), ph.ravel(), ps.ravel()
    n = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], 1)
    a = np.stack([np.cos(th) * np.cos(ph), np.cos(th) * np.sin(ph), -np.sin(th)], 1)
    b = np.stack([-np.sin(ph), np.cos(ph), 0 * ph], 1)
    d = np.cos(ps)[:, None] * a + np.sin(ps)[:, None] * b
    comps = np.stack([S[:, 0, 0], S[:, 1, 1], S[:, 2, 2], S[:, 0, 1], S[:, 0, 2], S[:, 1, 2]], 1)
    C = np.cov(comps.T, bias=True)
    c = np.stack(
        [
            n[:, 0] * d[:, 0],
            n[:, 1] * d[:, 1],
            n[:, 2] * d[:, 2],
            n[:, 0] * d[:, 1] + n[:, 1] * d[:, 0],
            n[:, 0] * d[:, 2] + n[:, 2] * d[:, 0],
            n[:, 1] * d[:, 2] + n[:, 2] * d[:, 1],
        ],
        1,
    )
    v = np.einsum("ki,ij,kj->k", c, C, c)
    vmax = v.max()
    idx = np.where(v >= vmax * (1 - tol))[0]
    out = []
    for k in idx:
        sn = np.einsum("i,tij,j->t", n[k], S, n[k])
        tmv = np.einsum("i,tij,j->t", d[k], S, n[k])
        ta = (tmv.max() - tmv.min()) / 2
        sa = (sn.max() - sn.min()) / 2
        sm = (sn.max() + sn.min()) / 2
        out.append(
            (
                (m * sm + sa) / ta,
                ta,
                sa,
                sm,
                v[k],
                np.degrees(th[k]),
                np.degrees(ph[k]),
                np.degrees(ps[k]),
            )
        )
    out.sort(key=lambda r: -r[0])
    return out, len(idx)


print("\nPart B: MVM reconstruction (grid search; ties -> largest rho, p.1060)")
cases = {
    1: ("25CrMo4", (210, 0, 0, 0, 0, 0, 105, 0, 0, 0.25)),
    2: ("25CrMo4", (220, 0, 0, 0, 0, 0, 110, 0, 0, 2)),
    3: ("25CrMo4", (242, 0, 0, 0, 0, 0, 121, 0, 90, 2)),
    4: ("25CrMo4", (196, 0, 0, 0, 0, 0, 98, 0, 0, 8)),
    7: ("39NiCrMo3", (259.5, 0, 0, 0, 0, 0, 149.8, 0, 0, 0.5)),
    8: ("39NiCrMo3", (266, 0, 0, 0, 0, 0, 153.6, 0, 0, 0.33)),
    9: ("34Cr4a", (263, 0, 0, 0, 0, 0, 132, 0, 0, 4)),
    10: ("GGG60", (186, 0, 0, 0, 0, 0, 93, 0, 0, 0.25)),
    11: ("GGG60", (185, 0, 0, 0, 0, 0, 93, 0, 0, 4)),
    12: ("30NCD16", (285, 0, 0, 0, 0, 0, 285, 0, 0, 0.25)),
    13: ("30NCD16", (290, 0, 0, 0, 0, 0, 290, 0, 0, 4)),
    14: ("34Cr4b", (200, 244, 200, 244, 0, 2, 0, 0, 0, 0)),
    15: ("St35", (130, 143, 130, 143, 0, 2, 0, 0, 0, 0)),
    16: ("St35", (140, 154, 140, 154, 90, 2, 0, 0, 0, 0)),
}
import sys

ng = int(sys.argv[1]) if len(sys.argv) > 1 else 37
for cid, (mname, args) in cases.items():
    a = list(args)
    if cid == 8:
        a[9] = 1 / 3
    S = history(*a, n=4000)
    s0, t0, _, m = mat[mname]
    out, nt = mvm(S, m)
    r = out[0]
    tab = [x for x in T6 if x[0] == cid][0]
    rho_c = min(r[0], t0 / (2 * t0 - s0))
    q = r[1] + (t0 - s0 / 2) * rho_c
    print(
        f"{cid:2d} ties={nt:5d} rho={r[0]:6.3f}(tab {tab[5]:5.3f}) tau~a={r[1]:7.2f}(tab {tab[2]}) sig~na={r[2]:7.2f}(tab {tab[3]}) sig~nm={r[3]:6.1f}(tab {tab[4]})  rho range over ties [{out[-1][0]:.3f},{r[0]:.3f}] -> taueq(max-rho rule)={q:.1f} err={100*(q-t0)/t0:.1f}% (tab {tab[7]})"
    )

print("\nPart C: phase convention for test 16 (Lambda=2, delta_x,y=90 deg)")
s0, t0, _, m = mat["St35"]
for label, shift in [
    ("sigma_y=a sin(2wt - 90deg)", 90),
    ("sigma_y=a sin(2(wt - 90deg)) i.e. -180deg", 180),
]:
    t = np.linspace(0, 1, 40000, endpoint=False)
    S = np.zeros((t.size, 3, 3))
    S[:, 0, 0] = 154 + 140 * np.sin(2 * np.pi * t)
    S[:, 1, 1] = 154 + 140 * np.sin(4 * np.pi * t - np.radians(shift))
    out, nt = mvm(S, m)
    r = out[0]
    q = r[1] + (t0 - s0 / 2) * min(r[0], t0 / (2 * t0 - s0))
    print(
        f"{label}: tau~a={r[1]:.2f} sig~na={r[2]:.2f} sig~nm={r[3]:.1f} rho={r[0]:.3f} taueq={q:.1f} (tab 123.21/123.21/154/1.362/143.6)"
    )
