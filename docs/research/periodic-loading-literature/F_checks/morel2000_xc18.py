"""Morel 2000 Sec. 4.5 (p.111-112): XC18 block test, saturation-only life law Eq. (25)-(27)."""

import numpy as np

sq = np.sqrt(np.pi)
f, t = 310.0, 179.0  # bending and torsion limits [STATED p.111]
a = sq * (t - f / 2) / (f / 3)
b = sq * t  # Eq. (10)


def tlim(Sa, Ta):
    """In-phase bending+torsion: C_A = max shear amp, T_S = sqrt(pi) C_A (H = sqrt(pi)), Eq. (13)-(14)."""
    CA = np.hypot(Sa / 2, Ta)
    Pa = Sa / 3
    Pm = 0.0
    TS = sq * CA
    if Pa == 0:
        TSlim = b - a * Pm
    else:
        fr = TS / Pa
        TSlim = (b - a * Pm) * fr / (a + fr)
    return CA, TSlim / sq


# q from the two S-N points (Eq. 26): N = q / (C_A/tlim - 1)
CAb, tb = tlim(350, 0)
CAt, tt = tlim(0, 200)
qb = 1.65e5 * (CAb / tb - 1)
qt = 1.73e5 * (CAt / tt - 1)
print(f"tlim bending {tb:.1f} (paper 155), torsion {tt:.1f} (paper 179)")
print(f"q from bending {qb:.0f}, from torsion {qt:.0f}, mean {(qb+qt)/2:.0f} (paper 20 800)")
q = 20800.0


def life(CA, tl):
    return q / (CA / tl - 1) if CA > tl else np.inf


for label, (Sa, Ta) in {"text (350,144)": (350, 144), "Fig.10b (250,144)": (250, 144)}.items():
    CAbt, tbt = tlim(Sa, Ta)
    for tl_used, tag in ((tbt, "computed"), (157.0, "printed 157")):
        D = 1e4 * (1 / life(CAb, tb) + 1 / life(CAbt, tl_used) + 1 / life(CAt, tt))
        print(
            f"{label}: C_A={CAbt:.1f}, tlim computed={tbt:.1f}; using {tag} {tl_used:.1f}: "
            f"D/sequence={D:.4f}, sequences={1/D:.2f}, N={3e4/D:.3g} (paper ~1.5e5, 5 sequences; exp 1.73e5)"
        )
# which (Sa) with Ta=144 gives tlim=157?
from scipy.optimize import brentq

Sa157 = brentq(lambda s: tlim(s, 144)[1] - 157.0, 1, 2000)
print(f"Sa giving tlim=157 with Ta=144: {Sa157:.1f}")
# one critical plane only (paper: 'one third of the damage')
