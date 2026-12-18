"""Recompute the three worked examples of Papadopoulos (1998) FFEMS 21:269-285, pp.277-283."""

import math
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from geom import longest_chords, longest_projection_means, mcc_papadopoulos, mcc_welzl, mrh  # noqa

a = 1.0
phi, th = math.radians(45), math.radians(30)
n = np.array([math.sin(th) * math.cos(phi), math.sin(th) * math.sin(phi), math.cos(th)])  # Eq.13
l = np.array([-math.sin(phi), math.cos(phi), 0.0])  # Eq.14
r = np.array([-math.cos(th) * math.cos(phi), -math.cos(th) * math.sin(phi), math.sin(th)])


def tau(sxx, syy):
    s = np.diag([sxx, syy, 0.0])
    return np.array([l @ s @ n, r @ s @ n])  # Eq.15


# Eq.20 check
print("Eq20 coeffs: tl=", l[0] * n[0], l[1] * n[1], " tr=", r[0] * n[0], r[1] * n[1])

R3 = math.sqrt(3)
# Example 1, Eq.17, triangular f: A f=0, B f=1, C f=0, D f=-1
ex1 = {k: (2 * a * f + 3 * a, a * f + 1.5 * a) for k, f in zip("ABCD", (0, 1, 0, -1))}
tab1 = {
    "A": (-3 / 8, -9 * R3 / 16),
    "B": (-5 / 8, -15 * R3 / 16),
    "C": (-3 / 8, -9 * R3 / 16),
    "D": (-1 / 8, -3 * R3 / 16),
}
# Example 2, Fig.8(a): sxx = a + a f, syy = a - a f (f: 0,1,0,-1)
ex2 = {k: (a + a * f, a - a * f) for k, f in zip("ABCD", (0, 1, 0, -1))}
tab2 = {"A": (0, -R3 / 4), "B": (0.5, -R3 / 4), "C": (0, -R3 / 4), "D": (-0.5, -R3 / 4)}
# Example 3, Fig.10: sxx 0 -> 2a at T/4 -> 0 at T ; syy 0 -> 2a at 3T/4 -> 0 at T
ex3 = {"A": (0, 0), "B": (2 * a, 2 * a / 3), "C": (4 * a / 3, 4 * a / 3), "D": (2 * a / 3, 2 * a)}
tab3 = {"A": (0, 0), "B": (-1 / 3, -1 / R3), "C": (0, -1 / R3), "D": (1 / 3, -1 / R3)}

for name, ex, tab in (
    ("Ex1/Table1", ex1, tab1),
    ("Ex2/Table2", ex2, tab2),
    ("Ex3/Table3", ex3, tab3),
):
    print("\n==", name)
    pts = []
    for k in "ABCD":
        t = tau(*ex[k])
        pts.append(t)
        print(
            f" {k}: computed ({t[0]:+.6f},{t[1]:+.6f})  table ({tab[k][0]:+.6f},{tab[k][1]:+.6f})"
            f"  {'OK' if np.allclose(t, tab[k], atol=1e-12) else 'MISMATCH'}"
        )
    P = np.array(pts)
    c, rad = mcc_papadopoulos(P)
    cw, rw = mcc_welzl(P)
    d, pairs = longest_chords(P)
    lp_amp, lp_means = longest_projection_means(P)
    lc_means = sorted({round(float(np.linalg.norm(0.5 * (P[i] + P[j]))), 12) for i, j in pairs})
    print(
        f" MCC (pairs+triples): centre {c}, |tau_m|={np.linalg.norm(c):.6f}, tau_a={rad:.6f};"
        f" Welzl r={rw:.6f}"
    )
    print(f" longest chord: tau_a={d/2:.6f}, distinct |tau_m| over tied chords = {lc_means}")
    print(
        f" longest projection: tau_a={lp_amp:.6f}, |tau_m| = {sorted({round(float(np.linalg.norm(m)),12) for m in lp_means})}"
    )
    print(f" MRH (Araujo 2011): {mrh(P)[0]:.6f}")

print("\nPaper values:")
print(
    " Eq21 tau_a = sqrt(31)/8 a =",
    math.sqrt(31) / 8,
    "; Eq22 tau_m = 3 sqrt(31)/16 a =",
    3 * math.sqrt(31) / 16,
)
print(" Eq23 tau_m = sqrt3/4 a =", R3 / 4, ", tau_a = a/2")
print(
    " Eq24/25 tau_m = (0,-2a/(3 sqrt3)) ->",
    -2 / (3 * R3),
    " tau_a = tau_m = 2a/(3 sqrt3) =",
    2 / (3 * R3),
)
print(" p.283 longest chord means: a/3 =", 1 / 3, ", a/sqrt3 =", 1 / R3)
print(
    " p.280 text 'tau_r = -sqrt3 a / sqrt4' literal value:",
    -R3 / 2,
    " vs Table 2 -sqrt3 a/4:",
    -R3 / 4,
)
