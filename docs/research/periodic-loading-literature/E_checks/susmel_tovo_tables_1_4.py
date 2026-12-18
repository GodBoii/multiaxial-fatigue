"""Arithmetic checks of Susmel & Tovo 2011 Tables 1-4 (pp.1064-1069)."""

import numpy as np

T1 = {
    "39NiCrMo3": (11.5, 22.9, 350.6, 267.0),
    "35NCD16": (9.5, 14.1, 392.9, 337.4),
    "SAE1045": (6.3, 12.5, 188.6, 156.6),
}
T2 = {
    "39NiCrMo3": (-11.4, 22.9, -91.7, 267, 1.456),
    "35NCD16": (-4.6, 14.1, -140.9, 337.4, 1.197),
    "SAE1045": (-6.2, 12.5, -62.3, 156.6, 1.257),
    "S460N": (-1.5, 9.6, -17.5, 116.7, 3.325),
}
print("Eqs (2),(3),(6): a=k-k0, b=k0, alpha=sigA/2-tauA, beta=tauA, rho_lim=tauA/(2tauA-sigA)")
for k_, (k, k0, sA, tA) in T1.items():
    print(
        k_,
        round(k - k0, 2),
        k0,
        round(sA / 2 - tA, 2),
        tA,
        round(tA / (2 * tA - sA), 3),
        "tab",
        T2[k_],
    )
# S460N: calibrated on in-phase and 90deg OOP CA curves, m=1, R=-1 (p.1069)
for lab, sx, txy, k, oop in [("IP", 107.3, 93.7, 8.8, False), ("OOP90", 110.6, 96.6, 7.8, True)]:
    if not oop:
        ta = np.hypot(sx / 2, txy)
        sna = sx / 2 * (1 + 0)  # proportional: sigma_n,a on max-shear plane = sigma_x/2
        # exact: sigma_n,a on max tau plane = sx/2 for in-phase tension+torsion
    else:
        th = np.radians(np.arange(0, 180, 0.01))
        amp = np.hypot(sx / 2 * np.sin(2 * th), txy * np.cos(2 * th))
        i = amp.argmax()
        ta = amp[i]
        sna = np.hypot(sx * np.cos(th[i]) ** 2, txy * np.sin(2 * th[i]))
    print(lab, "tau_a=%.2f sig_na=%.2f rho=%.3f k=%.1f" % (ta, sna, sna / ta, k))
r1, t1, k1 = 0.4969, 107.97, 8.8
r2, t2, k2 = 1.1449, 96.6, 7.8
al = (t2 - t1) / (r2 - r1)
be = t1 - al * r1
a = (k2 - k1) / (r2 - r1)
b = k1 - a * r1
print(
    "S460N fit: a=%.2f b=%.2f alpha=%.2f beta=%.2f rho_lim=-beta/(2alpha)=%.3f (tab -1.5 9.6 -17.5 116.7 3.325)"
    % (a, b, al, be, -be / (2 * al))
)
T3ax = [0.361, 0.283, 0.235, 0.491, 0.240, 0.240]
T3ax2 = [0.329, 0.259, 0.214, 0.444, 0.226, 0.226]
T3axF = [0.306, 0.240, 0.199, 0.413, 0.216, 0.216]
T3to = [0.103, 0.074, 0.060, 0.092, 0.079, 0.108, 0.150]
T3to2 = [0.094, 0.067, 0.055, 0.083, 0.075, 0.103, 0.143]
T3toF = [0.088, 0.063, 0.052, 0.078, 0.073, 0.099, 0.138]
print(
    "Table 3 averages axial",
    [round(np.mean(x), 3) for x in (T3ax, T3ax2, T3axF)],
    "tab 0.308 0.283 0.265",
)
print(
    "Table 3 averages torsion",
    [round(np.mean(x), 3) for x in (T3to, T3to2, T3toF)],
    "tab 0.095 0.089 0.084",
)
s = (np.mean(T3ax2) - np.mean(T3to2)) / (1.06 - 0)
print(
    "Dcr line through 2k-1 averages at rho=0,1.06: d1=%.3f d2=%.3f (tab 0.18, 0.09)"
    % (s, np.mean(T3to2))
)
T4b = [
    [0.254, 0.254, 0.116, 0.122, 0.426],
    [0.232, 0.232, 0.094, 0.099, 0.303],
    [0.201, 0.201, 0.071, 0.075, 0.231],
]
T4t = [
    [0.296, 0.404, 0.204, 0.181, 0.084, 0.090],
    [0.290, 0.396, 0.195, 0.173, 0.074, 0.080],
    [0.286, 0.390, 0.187, 0.166, 0.066, 0.073],
]
print("Table 4 averages bending", [round(np.mean(x), 3) for x in T4b], "tab 0.234 0.192 0.156")
print("Table 4 averages torsion", [round(np.mean(x), 3) for x in T4t], "tab 0.210 0.201 0.195")
