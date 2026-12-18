"""Scan in-plane (xy) family for Table 6 tests 1,2,3,4: variance of tau, tau~a, sigma~na vs theta."""

import numpy as np


def run(sa, ta, lam, dxxy, tab):
    t = np.linspace(0, 1 / min(1, 1 / lam) if lam < 1 else lam, 200001)  # period of slowest
    T = max(1.0, lam)  # f_x=1, f_xy=1/lam -> common period
    t = np.linspace(0, T, 200001)
    sx = sa * np.sin(2 * np.pi * t)
    txy = ta * np.sin(2 * np.pi * t / lam - np.radians(dxxy))
    best = None
    for th in np.radians(np.arange(0, 180, 0.25)):
        c, s = np.cos(th), np.sin(th)
        sn = sx * c * c + 2 * txy * s * c
        tt = -sx * s * c + txy * (c * c - s * s)
        v = tt.var()
        A = (tt.max() - tt.min()) / 2
        B = (sn.max() - sn.min()) / 2
        r = (th, v, A, B, B / A)
        d = abs(A - tab[0]) + abs(B - tab[1])
        if best is None or d < best[0]:
            best = (d, r)
    th, v, A, B, rho = best[1]
    print(
        f"closest in-plane to tab {tab}: theta={np.degrees(th):.2f} var={v:.1f} tau~a={A:.2f} sig~na={B:.2f} rho={rho:.3f}"
    )


for args in [
    (210, 105, 0.25, 0, (137.1, 237.5)),
    (220, 110, 2, 0, (130.2, 245)),
    (242, 121, 2, 90, (143.9, 269.7)),
    (196, 98, 8, 0, (132.3, 230.9)),
    (186, 93, 0.25, 0, (121.47, 210.4)),
    (263, 132, 4, 0, (132, 263)),
    (185, 93, 4, 0, (93, 185)),
]:
    run(*args)
print("--- full theta table, test 2 and 9 (variance flat?)")
for sa, ta, lam, d in [(220, 110, 2, 0), (263, 132, 4, 0), (185, 93, 4, 0)]:
    T = max(1.0, lam)
    t = np.linspace(0, T, 200001)
    sx = sa * np.sin(2 * np.pi * t)
    txy = ta * np.sin(2 * np.pi * t / lam - np.radians(d))
    for deg in [0, 10, 20, 30, 40, 45, 60, 90, 120, 150]:
        th = np.radians(deg)
        c, s = np.cos(th), np.sin(th)
        sn = sx * c * c + 2 * txy * s * c
        tt = -sx * s * c + txy * (c * c - s * s)
        A = (tt.max() - tt.min()) / 2
        B = (sn.max() - sn.min()) / 2
        print(sa, ta, lam, deg, round(tt.var(), 1), round(A, 2), round(B, 2), round(B / A, 3))
