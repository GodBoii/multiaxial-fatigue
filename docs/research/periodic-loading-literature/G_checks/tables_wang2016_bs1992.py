"""Arithmetic checks on Wang & Susmel 2016 (FIS 37:241-248) Table 2 and Bannantine & Socie 1992
(ASTM STP 1122:249-275) Tables 2-3 and text. Values typed from the papers."""

import math

print("Wang & Susmel 2016, Table 2 (p.244): bold values vs the p.243 estimates")
print("  tau'_f = sigma'_f/sqrt3, gamma'_f = sqrt3 eps'_f, b0 = b, c0 = c")
rows = {  # material: (eps_f, sigma_f, b, c, gamma_f, tau_f, b0, c0)
    "S45C (not bold)": (0.359, 923, -0.099, -0.519, 0.198, 685, -0.12, -0.36),
    "1050 QT (bold)": (2.01, 1346, -0.062, -0.725, 3.48, 777, -0.062, -0.725),
    "304L (bold)": (0.122, 1287, -0.145, -0.394, 0.211, 743, -0.145, -0.394),
}
for name, (ef, sf, b, c, gf, tf, b0, c0) in rows.items():
    print(
        f"  {name:16s} sigma'_f/sqrt3 = {sf / math.sqrt(3):7.1f} (table {tf}),"
        f" sqrt3 eps'_f = {math.sqrt(3) * ef:6.3f} (table {gf}), b0=b {b0 == b}, c0=c {c0 == c}"
    )

print("\nBannantine & Socie 1992, Table 2 (p.272): N_pred/N_exp")
t2 = [  # (test, N_exp, N_pred, printed ratio)
    ("PB2", 544, 770, 1.4),
    ("PB4", 678, 770, 1.1),
    ("PL2", 221, 109, 0.5),
    ("PL3", 185, 109, 0.6),
    ("NP4", 3715, 12453, 3.6),
    ("NP6", 1675, 7048, 4.2),
    ("NP5", 983, 3309, 3.4),
    ("NP3", 1003, 3309, 3.3),
]
for name, ne, npred, r in t2:
    print(f"  {name}: {npred}/{ne} = {npred / ne:.3f} (printed {r})")
print(f"  NP4 with the text value 13 453 (p.268): {13453 / 3715:.3f}")
print("  text p.261: bending shear-model prediction 773 blocks (tables: 770)")
print("\nText cross-checks")
print(
    f"  p.261 uniaxial SWT 4912 vs multiaxial tensile 2714: ratio {4912 / 2714:.2f} ('almost twice')"
)
print(f"  p.261 4912 vs shear 773: ratio {4912 / 773:.2f} ('over six times')")
print(
    f"  p.272 best uniaxial NP4 52 650 / 3715 = {52650 / 3715:.1f} ('factor of 14'); Table 3 prints 52 654"
)
