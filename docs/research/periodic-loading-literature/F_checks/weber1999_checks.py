"""Weber, Carmet, Kenmeugne, Robert 1999 (ESIS 25:218-231) checks [INFERRED computations]."""

import numpy as np

# Fig. 13 S-N curves (p.228)
s_m1 = lambda N: 10 ** (3.023 - np.log10(N) / 9.82)
t_m1 = lambda N: 559.748 - np.log10(N) / 0.01672
s_0 = lambda N: 921.476 - np.log10(N) / 0.01203
for N in (1e4, 1e5, 1.28e6, 2.06988e6):
    print(
        f"N={N:.4g}: s_-1={s_m1(N):.1f}  t_-1={t_m1(N):.1f}  s_0={s_0(N):.1f}  t/s={t_m1(N)/s_m1(N):.3f}"
    )
print("Carpinteri 2003 (same 10HNAP): s_af=252.3 at N0=1.282e6, m=9.82, t_af=182.0")
# RFB validity range 0.577 < t/s < 0.866 at the knees
# Lemaitre-Chaboche: N_f = (Rm - sa)/(a(sa - s_A)(beta+1)) * M0^beta / sa^beta, combined aM0^-beta
Rm, beta, aM0b = 566.0, 4.509, 2.714e-17
sA = s_m1(1.28e6)
for sa in (280, 300, 350, 400, 450, 500):
    N_lc = (Rm - sa) / ((sa - sA) * (beta + 1)) * sa ** (-beta) / aM0b
    N_b = 10 ** (9.82 * (3.023 - np.log10(sa)))
    print(f"sa={sa}: Eq.(15) N_f={N_lc:.3g}  Fig.13 Basquin N={N_b:.3g}  ratio={N_lc/N_b:.2f}")
# Table 3 (p.229) ratio statistics
exp = np.array([3273, 287, 398, 875, 1301, 2468, 1664, 848, 267, 342])
mi = np.array([5142, 189, 652, 505, 593, 971, 672, 322, 28, 308])
lc = np.array([650, 130, 416, 369, 390, 610, 548, 239, 19, 167])
for name, p in (("Miner", mi), ("L&C", lc)):
    r = exp / p
    print(
        f"{name}: exp/pred min {r.min():.2f} max {r.max():.2f} arith mean {r.mean():.2f} "
        f"geo mean {np.exp(np.log(r).mean()):.2f}  (paper: Miner 0.6-9.5 avg 2.4; L&C 1.0-14.0 avg 4.0)"
    )
print(
    "counting plane angles (p.230): phi0 = pi/sqrt7 =",
    round(np.degrees(np.pi / np.sqrt(7)), 2),
    "deg, gamma0 = pi/sqrt19 =",
    round(np.degrees(np.pi / np.sqrt(19)), 2),
    "deg",
)
