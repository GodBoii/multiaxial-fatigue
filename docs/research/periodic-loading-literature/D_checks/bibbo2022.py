"""Bibbo, Larsen, Baumgartner & Arora (2022) IJF 163:106997 - proposed method (Figs. 5-6, Eqs. 3-5)
and the Langlais variant of Fig. 4 with Eq. (6); check on the constant-amplitude signal of Fig. 8 /
Table 1. The signal is not given numerically: sigma = 100 cos(2 pi t / 10) (Fig. 8a, two cycles,
t in [0, 20] s) and tau_k = A_k cos(2 pi t/10 - phi_k) are fitted to Table 1 (INFERRED)."""

import numpy as np
from scipy.optimize import least_squares
from mcc import mcc


def reversals(x):
    idx = [0]
    for k in range(1, len(x) - 1):
        if (x[k] - x[idx[-1]]) * (x[k + 1] - x[k]) < 0 and x[k] != x[idx[-1]]:
            idx.append(k)
    idx.append(len(x) - 1)
    return idx


def astm_idx(x, rev):
    """Fig. 5: ASTM 3-point saving (range, count, rs, re) as reversal ordinal numbers (1-based)."""
    RF, stk = [], []  # stk entries: reversal ordinal s (1-based); newest last
    for s in range(1, len(rev) + 1):
        stk.append(s)
        while len(stk) >= 3:
            X = abs(x[rev[stk[-1] - 1]] - x[rev[stk[-2] - 1]])
            Y = abs(x[rev[stk[-2] - 1]] - x[rev[stk[-3] - 1]])
            if X < Y:
                break
            if len(stk) == 3:
                RF.append((Y, 0.5, stk[-3], stk[-2]))
                stk.pop(0)
            else:
                RF.append((Y, 1.0, stk[-3], stk[-2]))
                del stk[-3:-1]
    for k in range(len(stk) - 1):
        RF.append((abs(x[rev[stk[k + 1] - 1]] - x[rev[stk[k] - 1]]), 0.5, stk[k], stk[k + 1]))
    return RF


def proposed(sig, tau, rev):
    N = len(sig)
    r = np.array(rev, float)
    mid = (r[1:] - r[:-1]) / 2 + r[:-1]  # Eq. (3)
    bounds = (
        [(0, mid[0])] + list(zip(mid[:-1], mid[1:])) + [(mid[-1], N - 1)]
    )  # Eq. (4) + appended rows
    out = []
    for Y, c, rs, re in astm_idx(sig, rev):
        sel = []
        for s in (rs, re):
            lo, hi = bounds[s - 1]
            sel.append(
                tau[int(np.ceil(lo)) : int(np.floor(hi)) + 1]
            )  # Eq. (5) (index rounding INFERRED)
        O, R = mcc(np.vstack(sel))
        out.append((Y, c, rs, re, O[0], O[1], R))
    return out


def langlais_bibbo(sig, tau):
    """Fig. 4 of Bibbo (Langlais as implemented there), Eq. (6) for the shear 'range'."""
    stk = []
    cyc = []

    def mk(k):
        return dict(j=sig[k], mx=tau[k].copy(), mn=tau[k].copy())

    stk.append(mk(0))
    for k in range(1, len(sig)):
        if len(stk) > 1 and (sig[k] - stk[-1]["j"]) * (stk[-1]["j"] - stk[-2]["j"]) >= 0:
            stk[-2]["mx"] = np.maximum(stk[-1]["mx"], stk[-2]["mx"])
            stk[-2]["mn"] = np.minimum(stk[-1]["mn"], stk[-2]["mn"])
            stk.pop()
        stk.append(mk(k))
        while len(stk) > 2:
            X = abs(stk[-1]["j"] - stk[-2]["j"])
            Y = abs(stk[-2]["j"] - stk[-3]["j"])
            if X < Y:
                break
            mx = np.maximum(stk[-2]["mx"], stk[-3]["mx"])
            mn = np.minimum(stk[-2]["mn"], stk[-3]["mn"])
            cyc.append((Y, 1.0, float(np.sqrt(((mx - mn) ** 2).sum()))))
            if len(stk) > 3:  # Bibbo's added check
                stk[-4]["mx"] = np.maximum.reduce([stk[-2]["mx"], stk[-3]["mx"], stk[-4]["mx"]])
                stk[-4]["mn"] = np.minimum.reduce([stk[-2]["mn"], stk[-3]["mn"], stk[-4]["mn"]])
            del stk[-3:-1]
    return cyc


def signal(p, dt=0.01):
    A1, A2, f1, f2 = p
    t = np.arange(0, 20 + dt / 2, dt)
    w = 2 * np.pi / 10
    return t, 100 * np.cos(w * t), np.c_[A1 * np.cos(w * t - f1), A2 * np.cos(w * t - f2)]


target = np.array([72.1, 72.1, 72.1, 63.0, -5.8, -7.0])


def resid(p):
    t, s, ta = signal(p)
    res = proposed(s, ta, reversals(s))
    return np.array([res[0][6], res[1][6], res[2][6], res[3][6], res[3][4], res[3][5]]) - target


best = None
for f1 in np.radians([0, 30, 45, 60, 90]):
    for f2 in np.radians([0, 30, 45, 60, 90]):
        sol = least_squares(
            resid, [40, 60, f1, f2], bounds=([0, 0, -np.pi, -np.pi], [200, 200, np.pi, np.pi])
        )
        if best is None or sol.cost < best.cost:
            best = sol
print(
    "fit A1, A2, phi1[deg], phi2[deg] =",
    np.round(best.x[:2], 2),
    np.round(np.degrees(best.x[2:]), 2),
    " residuals",
    np.round(best.fun, 2),
)
for p in [best.x, [40, 60, np.radians(45), np.radians(45)]]:
    t, s, ta = signal(p)
    rev = reversals(s)
    print(
        f"\nsignal A=({p[0]:.2f},{p[1]:.2f}) phi=({np.degrees(p[2]):.1f},{np.degrees(p[3]):.1f}) deg; reversal times {t[rev]}"
    )
    for Y, c, rs, re, ox, oy, R in proposed(s, ta, rev):
        print(f"   proposed: Y={Y:.0f} c={c} rs={rs} re={re} O=({ox:.1f},{oy:.1f}) R={R:.1f}")
    for Y, c, d in langlais_bibbo(s, ta):
        print(
            f"   Langlais(Bibbo Fig.4)+Eq.(6): Y={Y:.0f} c={c} dtau_Eq6={d:.1f} (half: {d/2:.1f})"
        )
print(
    "\nTable 1 (paper): R = 72.1,72.1,72.1,63.0; O4=(-5.8,-7.0). Table 3: Langlais 2 x (200, 72.1)"
)
