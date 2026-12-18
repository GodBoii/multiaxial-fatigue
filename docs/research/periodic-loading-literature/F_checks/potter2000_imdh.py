"""Pötter, Yousefi, Zenner 2000 (ASTM STP 1387:157-172), Eqs. (1)-(5), Figs. 4-6 [INFERRED setup].

Assumptions not stated in the paper (each one is a guess, so this is NOT a reproduction test):
 - plane stress at the surface; intersecting planes perpendicular to the surface, normal at angle phi
   in [0, pi) from the specimen axis (Fig. 1 shows phi in 0..180 deg);
 - tau_phi, sigma_phi are the in-surface plane stresses; their amplitudes are harmonic magnitudes;
 - sigma_eq = c_tau tau_phi_a + c_sigma sigma_phi_a (Eq. 1) entered in the bending S-N curve (Eq. 5);
 - c_tau, c_sigma from pure bending and pure torsion lives (both slopes k equal, so life independent);
 - CA damage per cycle D_phi = (sigma_eq / sigma_f)^-k / N_f.
"""

import numpy as np
from scipy.optimize import fsolve

phi = np.linspace(0, np.pi, 3601)[:-1]
k = 5.0


def amps(sa, ta, delta):
    # sigma_x = sa sin wt, tau_xy = ta sin(wt - delta)
    c, s = np.cos(phi), np.sin(phi)
    # normal and shear on plane with normal n = (c, s): sigma_n = sx c^2 + 2 txy c s; tau = -sx c s + txy (c^2 - s^2)
    sn = np.abs(sa * c**2 + 2 * ta * c * s * np.exp(-1j * delta))
    tn = np.abs(-sa * c * s + ta * (c**2 - s**2) * np.exp(-1j * delta))
    return sn, tn


def D(sa, ta, delta, ct, cs, mode):
    sn, tn = amps(sa, ta, delta)
    d = (ct * tn + cs * sn) ** k
    if mode == "CP":
        return d.max()
    if mode == "IMDH":
        return d.mean()
    if mode == "IQDH":
        return np.sqrt((d**2).mean())


def calibrate(ratio, mode):
    # bending sa=1 -> D = 1 ; torsion ta=1 -> D = (1/ratio)^k  (ratio = tau_f/sigma_f)
    f = lambda x: [
        np.log(D(1, 0, 0, *x, mode)),
        np.log(D(0, 1, 0, *x, mode)) - k * np.log(1 / ratio),
    ]
    return fsolve(f, [1.0, 0.5])


for ratio in (230 / 400, 1 / np.sqrt(3), 0.7, 0.8, 0.9):
    row = []
    for mode in ("CP", "IMDH", "IQDH"):
        ct, cs = calibrate(ratio, mode)
        r = D(1, 0.5, 0, ct, cs, mode) / D(1, 0.5, np.pi / 2, ct, cs, mode)
        row.append(f"{mode}: c=({ct:.3f},{cs:.3f}) N90/N0={r:.2f}")
    print(f"tau_f/sigma_f={ratio:.3f}: " + "; ".join(row))
print(
    "Read from figures (approx.): Fig.4 at 90 deg (tau_f/sigma_f printed 'sqrt3'): CP~3.0, IMDH~1.45, IQDH~1.2;"
    " Fig.5 tau_a/sigma_a=0.5: CP~2.8, IMDH~1.3; Fig.6 at ~0.58: CP~2.45, IMDH~1.25"
)
ratio = 230 / 400
for mode in ("CP", "IMDH"):
    ct, cs = calibrate(ratio, mode)
    print(
        mode,
        "Fig.5 tau_a/sigma_a 0.2/0.5/0.8:",
        [
            round(D(1, x, 0, ct, cs, mode) / D(1, x, np.pi / 2, ct, cs, mode), 2)
            for x in (0.2, 0.5, 0.8)
        ],
    )
