"""Recompute Araujo et al. (2011) IJF 33:1092-1100: tau_a (MCC, MRH) on the critical plane of
Eqs. (14)-(16) and the MWCM error index EI of Eq. (13), for Table 1.

Assumed (not stated in the paper, [INFERRED]): sigma_x(t) = sxa sin(wt),
tau_xy(t) = txa sin(lambda_xy w t - beta); one period = lcm of the two periods;
NT samples per period; plane grid of 1 deg on two spherical angles (paper: 1 deg).
MCC exact (Welzl on the convex hull of the samples) instead of the paper's incremental
algorithm (chi = 0.05, cf = 1e-6); MRH maximised on a fine angle grid and also with the
paper's 10-deg steps.
"""

import math
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from geom import hull, mcc_welzl  # noqa

TABLE1 = [  # test, f-1, t-1, sxa, txa, lambda_xy, beta
    (1, 319.9, 196.2, 138.1, 167.1, 1, 0),
    (2, 319.9, 196.2, 140.4, 169.9, 1, 30),
    (3, 319.9, 196.2, 145.7, 176.3, 1, 60),
    (4, 319.9, 196.2, 150.2, 181.7, 1, 90),
    (5, 319.9, 196.2, 245.3, 122.6, 1, 0),
    (6, 319.9, 196.2, 249.7, 124.8, 1, 30),
    (7, 319.9, 196.2, 252.4, 126.2, 1, 60),
    (8, 319.9, 196.2, 258.0, 129.0, 1, 90),
    (9, 319.9, 196.2, 299.1, 62.8, 1, 0),
    (10, 319.9, 196.2, 304.5, 63.9, 1, 90),
    (11, 415.0, 259.0, 263, 132, 4, 0),
    (12, 275.0, 249.0, 186, 93, 0.25, 0),
    (13, 275.0, 249.0, 185, 93, 4, 0),
    (14, 585.0, 405.0, 285, 285, 0.25, 0),
    (15, 585.0, 405.0, 290, 290, 4, 0),
    (16, 585.0, 405.0, 259.5, 150.0, 2, 0),
    (17, 585.0, 405.0, 266.0, 153.6, 3, 0),
    (18, 340.0, 228.0, 210, 105, 0.25, 0),
    (19, 340.0, 228.0, 220, 110, 2, 0),
    (20, 340.0, 228.0, 242, 121, 2, 90),
    (21, 340.0, 228.0, 196, 98, 8, 0),
]
# Values stated in the text (p.1098): EI of tests 12, 13
STATED = {12: {"MCC": 28.4, "MRH": -2.9}, 13: {"MCC": 26.0, "MRH": -2.2}}


def mrh_on(H, phis):
    u1 = np.stack([np.cos(phis), np.sin(phis)], 1)
    u2 = np.stack([-np.sin(phis), np.cos(phis)], 1)
    s1, s2 = H @ u1.T, H @ u2.T
    return np.sqrt((0.5 * (s1.max(0) - s1.min(0))) ** 2 + (0.5 * (s2.max(0) - s2.min(0))) ** 2)


FINE = np.radians(np.arange(0, 90, 0.25))
COARSE = np.radians(np.arange(0, 90, 10.0))


def run(test, f, t, sxa, txa, lam, beta, NT=720, step=1.0, tol=0.01):
    fr = Fraction(lam).limit_denominator(100)
    period = 2 * math.pi * fr.denominator  # in units of w t
    tt = np.linspace(
        0,
        period,
        NT * max(1, fr.denominator) * max(1, fr.numerator) // max(1, fr.numerator),
        endpoint=False,
    )
    tt = np.linspace(0, period, int(NT * fr.denominator * max(1.0, float(fr))), endpoint=False)
    sx = sxa * np.sin(tt)
    tx = txa * np.sin(lam * tt - math.radians(beta))
    angs = np.radians(np.arange(0, 180 + 1e-9, step))
    rows = []
    for phi in angs:
        for th in angs:
            n = np.array(
                [math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)]
            )
            a = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < 0.9 else np.cross(n, [1.0, 0, 0])
            a /= np.linalg.norm(a)
            b = np.cross(n, a)
            # traction t = S n with S = [[sx, tx, 0],[tx, 0, 0],[0,0,0]]
            tvec = np.stack([sx * n[0] + tx * n[1], tx * n[0], np.zeros_like(sx)], 1)
            sn = tvec @ n
            P = np.stack([tvec @ a, tvec @ b], 1)
            H = hull(P)
            c, r = mcc_welzl(H)
            rows.append((phi, th, r, mrh_on(H, FINE).max(), mrh_on(H, COARSE).max(), sn.max()))
    R = np.array(rows)
    out = {}
    kap, lamb = t - f / 2, t
    for name, col in (("MCC", 2), ("MRH", 3), ("MRH10", 4)):
        ta = R[:, col]
        cand = ta >= (1 - tol) * ta.max()  # Eq.(15), 'at least 99 %' (p.1097)
        k = np.flatnonzero(cand)[np.argmax(R[cand, 5])]  # Eq.(16)
        ta_c, sn_c = R[k, col], R[k, 5]
        ei = 100 * (ta_c + kap * sn_c / ta_c - lamb) / lamb  # Eq.(13)
        out[name] = (ta.max(), ta_c, sn_c, ei)
    return out


if __name__ == "__main__":
    sel = [int(a) for a in sys.argv[1:]] or [r[0] for r in TABLE1]
    step = 1.0
    for r in TABLE1:
        if r[0] not in sel:
            continue
        o = run(*r, step=step)
        s = " | ".join(
            f"{k}: max {v[0]:7.2f} crit {v[1]:7.2f} sn {v[2]:7.2f} EI {v[3]:+6.2f}"
            for k, v in o.items()
        )
        print(
            f"test {r[0]:2d}: {s}" + (f"   [stated EI {STATED[r[0]]}]" if r[0] in STATED else ""),
            flush=True,
        )
