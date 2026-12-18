"""Checks on Anes, Reis, Li, Fonte & de Freitas (2014) IJF 62:21-33."""

import numpy as np

N = np.array([1e3, 1e4, 1e5, 1e6, 1e7])
AC = 864.78 * N**-0.061  # Table 4 case 2 (pure shear reference)
trend = {
    1: (1204.3, -0.071, 0.0, 0.0),
    3: (938.81, -0.052, 312.94, -0.052),
    4: (1025.7, -0.066, 592.3, -0.066),
    5: (1132.5, -0.116, 1132.5, -0.116),
}
paper = {  # Tables 5-8: AC, AB, AD, BC, ssf
    1: (
        [567, 493, 428, 372, 324],
        [0] * 5,
        [737, 626, 532, 452, 383],
        [0] * 5,
        [0.77, 0.79, 0.81, 0.82, 0.84],
    ),
    3: (
        [567, 493, 428, 372, 324],
        [219, 194, 172, 153, 135],
        [656, 582, 516, 458, 406],
        [349, 299, 256, 220, 188],
        [0.53, 0.51, 0.50, 0.48, 0.46],
    ),
    4: (
        [567, 493, 428, 372, 324],
        [375, 323, 277, 238, 204],
        [650, 558, 480, 412, 354],
        [192, 171, 151, 134, 119],
        [0.30, 0.31, 0.32, 0.33, 0.34],
    ),
    5: (
        [567, 493, 428, 372, 324],
        [508, 389, 298, 228, 175],
        [508, 389, 298, 228, 175],
        [59, 104, 131, 144, 149],
        [0.12, 0.27, 0.44, 0.63, 0.85],
    ),
}
print("Tables 5-8 recomputed from Table 4 trend lines (AC = 864.78 N^-0.061):")
for c, (Ca, ba, Ct, bt) in trend.items():
    AD = Ca * N**ba
    AB = Ct * N**bt
    BC = AC - AB
    ssf = BC / AD
    p = paper[c]
    print(f" case {c}: AC {np.round(AC).astype(int)} (paper {p[0]})")
    print(
        f"         AB {np.round(AB).astype(int)} (paper {p[1]})  AD {np.round(AD).astype(int)} (paper {p[2]})"
    )
    print(
        f"         BC {np.round(BC).astype(int)} (paper {p[3]})  ssf {np.round(ssf,2)} (paper {p[4]})"
    )

lam = {1: 0.0, 3: np.arctan(0.33), 4: np.arctan(0.58), 5: np.arctan(1.0)}
print(
    "\nlambda = atan(sar): case3 %.3f case4 %.3f case5 %.3f (Table 9: 0.32 0.52 0.79)"
    % (lam[3], lam[4], lam[5])
)
print(
    "  note atan(sqrt(3)/3=0.577)=%.3f; Fig.3 labels cases 3/4/5 as 30/45/60 deg in sqrt(3)tau-sigma space:"
    " tan(30)/sqrt3=%.3f tan(45)/sqrt3=%.3f tan(60)/sqrt3=%.3f"
    % (
        np.arctan(0.577),
        np.tan(np.radians(30)) / np.sqrt(3),
        np.tan(np.radians(45)) / np.sqrt(3),
        np.tan(np.radians(60)) / np.sqrt(3),
    )
)

# Eq. (31)
a, b, c_, d, f, g, h, i = 2.69, -9.90e-3, 1.69e-5, -9.52e-9, -5.99, 11.72, -8.04, 1.63


def ssf(sa, l):
    return a + b * sa + c_ * sa**2 + d * sa**3 + f * l**2 + g * l**3 + h * l**4 + i * l**5


T9 = np.array(
    [
        [688, 0, 0.77],
        [601, 0, 0.79],
        [524, 0, 0.81],
        [458, 0, 0.82],
        [400, 0, 0.84],
        [656, 0.32, 0.53],
        [582, 0.32, 0.51],
        [516, 0.32, 0.50],
        [458, 0.32, 0.48],
        [406, 0.32, 0.46],
        [650, 0.52, 0.30],
        [558, 0.52, 0.31],
        [480, 0.52, 0.32],
        [412, 0.52, 0.33],
        [354, 0.52, 0.34],
        [508, 0.79, 0.12],
        [389, 0.79, 0.27],
        [298, 0.79, 0.44],
        [228, 0.79, 0.63],
        [175, 0.79, 0.85],
        [0, 1.57, 0.38],
        [0, 1.57, 0.39],
        [0, 1.57, 0.40],
        [0, 1.57, 0.41],
        [0, 1.57, 0.42],
    ]
)
pred = ssf(T9[:, 0], T9[:, 1])
res = T9[:, 2] - pred
R2 = 1 - (res**2).sum() / ((T9[:, 2] - T9[:, 2].mean()) ** 2).sum()
print("\nEq. (31) at Table 9 points (paper R^2 = 0.98):")
for row, p in zip(T9, pred):
    print(f"  sa={row[0]:5.0f} lam={row[1]:.2f} ssf_T9={row[2]:.2f} ssf_Eq31={p:6.3f}")
print(f"  R^2 = {R2:.3f}")
# refit Eq 31 form by least squares to Table 9 to see whether printed coefficients are rounded
Xd = np.c_[
    np.ones(len(T9)),
    T9[:, 0],
    T9[:, 0] ** 2,
    T9[:, 0] ** 3,
    T9[:, 1] ** 2,
    T9[:, 1] ** 3,
    T9[:, 1] ** 4,
    T9[:, 1] ** 5,
]
coef, *_ = np.linalg.lstsq(Xd, T9[:, 2], rcond=None)
pr = Xd @ coef
print(
    "  least-squares refit of the Eq.(31) form on Table 9:",
    np.array2string(coef, precision=4),
    " R^2=%.3f" % (1 - ((T9[:, 2] - pr) ** 2).sum() / ((T9[:, 2] - T9[:, 2].mean()) ** 2).sum()),
)
# Table 9 sa for lambda=0 rows vs Table 5 AD
print(
    "  Table 9 lambda=0 sa = 688,601,524,458,400 vs Table 5 AD = 737,626,532,452,383;"
    " 1204.3 N^-0.071 gives",
    np.round(1204.3 * N**-0.071).astype(int),
)
for p_ in [0.07, 0.066, 0.06, 0.059, 0.058]:
    pass

# Case 6 (Fig. 14): sigma_a=510, tau_a=294, 90 deg out of phase; equivalent stress 434 MPa (text p.31)
th = np.linspace(0, 2 * np.pi, 64 * 100 + 1)
sig = 510 * np.sin(th)
tau = 294 * np.cos(th)
lam6 = np.arctan(np.abs(tau) / np.maximum(np.abs(sig), 1e-12))
s6 = ssf(np.abs(sig), lam6)
for nm, val in [
    ("max(tau + ssf*sigma) signed", np.max(tau + s6 * sig)),
    ("max(|tau| + ssf*|sigma|)", np.max(np.abs(tau) + s6 * np.abs(sig))),
]:
    print(f"\ncase 6 510/294: {nm} = {val:.1f} MPa (paper 434)")
th64 = np.linspace(0, 2 * np.pi, 65)
sig = 510 * np.sin(th64)
tau = 294 * np.cos(th64)
l64 = np.arctan(np.abs(tau) / np.maximum(np.abs(sig), 1e-12))
print(
    "  64 samples/cycle (Fig.13 axis): signed max = %.1f"
    % np.max(tau + ssf(np.abs(sig), l64) * sig)
)
# lives of Table 10 from case 2 trend line
T10 = np.array(
    [
        [450, 260, 1e6],
        [465, 269, 618128],
        [475, 274, 316712],
        [485, 280, 197548],
        [490, 283, 107374],
        [495, 286, 97548],
        [510, 294, 56411],
    ]
)
print(
    "\nTable 10 lives predicted with tau_eqv (signed max, fine sampling) and tau = 864.78 N^-0.061:"
)
for sa, ta, Nf in T10:
    sig = sa * np.sin(th)
    tau = ta * np.cos(th)
    l_ = np.arctan(np.abs(tau) / np.maximum(np.abs(sig), 1e-12))
    te = np.max(tau + ssf(np.abs(sig), l_) * sig)
    Np = (te / 864.78) ** (-1 / 0.061)
    print(
        f"  sa={sa:.0f} ta={ta:.0f} tau_eqv={te:6.1f}  N_pred={Np:10.0f}  N_exp={Nf:9.0f}  ratio={Np/Nf:6.2f}"
    )
