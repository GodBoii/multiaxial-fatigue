"""Try to reproduce Part 2 Table 2 Wang/Brown damage sums from Eq. (6) of Part 1 + Table 1."""

import numpy as np
from scipy.optimize import brentq

E = 205e3
nu = 0.28
sf = 1114.0
ef = 0.259
b = -0.097
c = -0.515


def twoNf(eh):
    f = lambda x: sf / E * np.exp(b * x) + ef * np.exp(c * x) - eh
    return np.exp(brentq(f, -5, 60))


def eh_uni(de):
    return de / 2


def eh_tor(dg, nup, S):
    return 0.5 * dg / (1 + nup + (1 - nup) * S)


# plane strain (Case B, S=0): eps1=e, eps2=0, eps3=? -> gamma_max = eps1-eps3
def eh_ps(de, nup):
    # plane strain e2=0, sigma3=0: eps3 = -nup/(1-nup)*eps1 ; Case B gamma_max=eps1-eps3, S=0
    return 0.5 * de * (1 + nup / (1 - nup)) / (1 + nup)


def eh_eb(de, nup):
    # equibiaxial e1=e2=e, eps3=-2nup/(1-nup) e
    return 0.5 * de * (1 + 2 * nup / (1 - nup)) / (1 + nup)


rows = [
    ("A1", 0.6, "u", 4, 0.6, "t", 30, 60, 0.234),
    ("A2", 0.4, "u", 4, 0.6, "t", 30, 222, 0.487),
    ("A3", 0.4, "u", 2, 0.6, "t", 15, 400, 0.590),
    ("B4", 0.3, "u", 30, 1.2, "t", 4, 130, 0.448),
    ("B5", 0.3, "u", 15, 1.0, "t", 4, 210, 0.427),
    ("B6", 0.3, "u", 30, 0.9, "t", 6, 96, 0.263),
    ("C7", 0.3, "p", 30, 1.2, "t", 4, 76, 0.414),
    ("C8", 0.3, "p", 30, 0.25, "e", 4, 36, 0.122),
    ("C9", 0.3, "p", 10, 0.25, "e", 6, 356, 0.679),
]
S = 1.38
for interp in ["range", "amp"]:
    for nup in [0.28, 0.5]:
        for lifeunit in ["blocks", "cycles"]:
            out = []
            for r in rows:
                name, x1, k1, n1, x2, k2, n2, L, D = r

                def eh(x, k):
                    d = x / 100 * (1 if interp == "range" else 2)
                    return {
                        "u": eh_uni(d),
                        "t": eh_tor(d, nup, S),
                        "p": eh_ps(d, nup),
                        "e": eh_eb(d, nup),
                    }[k]

                N1 = twoNf(eh(x1, k1)) / 2
                N2 = twoNf(eh(x2, k2)) / 2
                if lifeunit == "blocks":
                    dmg = L * (n1 / N1 + n2 / N2)
                else:
                    nb = L / (n1 + n2)
                    dmg = nb * (n1 / N1 + n2 / N2)
                out.append(dmg / D)
            print(interp, nup, lifeunit, " ".join(f"{v:.2f}" for v in out))
