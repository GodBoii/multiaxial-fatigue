"""Recompute Tables 1, 3 and 4 of Bernasconi & Papadopoulos (2005) Comput Mater Sci 34:355-368."""

import math
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from geom import mcc, mcc_papadopoulos  # noqa

T = 2 * math.pi


def sample(n, scheme):
    if scheme == "i/n, i=0..n-1":
        return np.arange(n) * T / n
    if scheme == "linspace(0,T,n)":
        return np.linspace(0, T, n)
    if scheme == "i/n, i=1..n":
        return np.arange(1, n + 1) * T / n
    if scheme == "linspace(0,T,n+1)":
        return np.linspace(0, T, n + 1)
    raise ValueError(scheme)


SCHEMES = ("i/n, i=0..n-1", "linspace(0,T,n)", "linspace(0,T,n+1)")


def path1(t):  # Eq.(18)
    return np.stack([100 * np.sin(t), 100 * np.sin(2 * t - math.pi / 4)], 1)


def path3(t):  # Eq.(19)
    return np.stack(
        [
            100 * np.sin(t) + 50 * np.cos(2 * t) + 50,
            100 * np.sin(2 * t - math.pi / 3) + 50 * np.sin(t),
        ],
        1,
    )


tab1 = {
    30: (124.737, 18.0570),
    60: (124.879, 17.8393),
    120: (124.983, 17.6776),
    240: (124.983, 17.6776),
}
tab4 = {
    30: (139.370, 39.3432, 23.8853),
    60: (139.847, 39.2287, 23.4603),
    120: (140.058, 39.3420, 23.6898),
    240: (140.074, 39.3240, 23.6808),
}

print("== Table 1 (Eq.18): tau_a, |tau_m|")
for scheme in SCHEMES:
    print(" sampling:", scheme)
    for n, (ta, tm) in tab1.items():
        c, r = mcc(path1(sample(n, scheme)))
        print(
            f"  n={n:4d} computed tau_a={r:10.4f} |tau_m|={np.linalg.norm(c):9.4f} centre=({c[0]:+.4f},{c[1]:+.4f})"
            f" | table {ta:9.3f} {tm:8.4f} | d_tau_a={r-ta:+.4f} d_tau_m={np.linalg.norm(c)-tm:+.4f}"
        )
tt = np.linspace(0, T, 2_000_001)
c, r = mcc(path1(tt))
print(
    f" continuous limit (2e6 samples): tau_a={r:.4f}, |tau_m|={np.linalg.norm(c):.4f}, centre={c}"
)
print(f" closed-form guess 125 / 12.5*sqrt2: {125.0:.4f} {12.5*math.sqrt(2):.4f}")

print("\n== Table 4 (Eq.19): tau_a, tau_u,m, tau_v,m")
for scheme in SCHEMES:
    print(" sampling:", scheme)
    for n, (ta, cu, cv) in tab4.items():
        c, r = mcc(path3(sample(n, scheme)))
        print(
            f"  n={n:4d} computed {r:10.4f} {c[0]:9.4f} {c[1]:9.4f} | table {ta:9.3f} {cu:8.4f} {cv:8.4f}"
        )
c, r = mcc(path3(tt))
print(f" continuous limit: tau_a={r:.4f}, centre=({c[0]:.4f},{c[1]:.4f})")

print("\n== Table 2/3 (Weber et al. 10-point path), n = 10")
s3 = math.sqrt(3)
W = np.array(
    [
        [14, 15],
        [11, 81 / 4],
        [7, 11 + 5 * s3],
        [5, 15],
        [6, 6],
        [7, 11 - 5 * s3],
        [11, 7 / 4],
        [15, 9],
        [21, 10],
        [22, 11],
    ]
)
c, r = mcc_papadopoulos(W)
print(
    f" exact (pairs+triples): tau_a={r:.6f} centre=({c[0]:.6f},{c[1]:.6f}) | table 10.0000 12.0000 11.0000"
)
print(" distances from (12,11):", np.round(np.linalg.norm(W - [12, 11], axis=1), 4))

# Interpolated versions: periodic cubic spline; parameterisation not stated -> try two.
from scipy.interpolate import CubicSpline  # noqa

tab3 = {
    20: (10.3454, 12.4503, 10.8670),
    40: (10.3565, 12.4402, 10.8827),
    80: (10.3827, 12.5021, 10.8830),
    160: (10.3851, 12.4996, 10.8800),
}
Wc = np.vstack([W, W[:1]])
for par in ("uniform", "chord"):
    if par == "uniform":
        s = np.arange(11.0)
    else:
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Wc, axis=0), axis=1))])
    cs = CubicSpline(s, Wc, bc_type="periodic")
    print(f" spline parameter = {par}")
    for n, (ta, cu, cv) in tab3.items():
        for scheme in ("i/n, i=0..n-1",):
            q = np.arange(n) * s[-1] / n
            c, r = mcc(cs(q))
            print(
                f"  n={n:4d} computed {r:9.4f} {c[0]:8.4f} {c[1]:8.4f} | table {ta:8.4f} {cu:8.4f} {cv:8.4f}"
            )
    c, r = mcc(cs(np.linspace(0, s[-1], 400001)))
    print(f"  continuous spline limit: {r:.4f} ({c[0]:.4f},{c[1]:.4f})")
