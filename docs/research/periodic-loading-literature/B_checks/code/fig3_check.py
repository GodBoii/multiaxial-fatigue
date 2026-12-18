import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np
from wb_count import count

# Vertices digitised from Part 1 Fig. 2 (shape/order) and Fig. 3 top (time, values in %): APPROXIMATE
V = np.array(
    [  # t, axial %, shear %
        [0, 0.82, 1.41],
        [60, -0.80, 0.05],
        [120, 0.80, 0.70],
        [143, 0.05, 1.38],
        [185, 0.80, -0.66],
        [225, -0.38, 0.00],
        [242, -0.03, -0.58],
        [275, -0.78, -1.30],
        [340, 0.82, 1.41],
    ]
)
t = np.arange(0, 341, 1.0)
e = np.interp(t, V[:, 0], V[:, 1])
g = np.interp(t, V[:, 0], V[:, 2])
names = {0: "A", 60: "B", 120: "G", 143: "M", 185: "H", 225: "O", 242: "P6", 275: "D", 340: "E/K"}
for nu_p in (0.5,):
    for dt in (1.0, 5.0):
        t = np.arange(0, 341, dt)
        e = np.interp(t, V[:, 0], V[:, 1])
        g = np.interp(t, V[:, 0], V[:, 2])
        for variant in ("eq5", "fig"):
            rv = count(t, e, g, nu_p, variant)
            print(f"dt={dt} nu_p={nu_p} variant={variant}: {len(rv)} reversals")
            for r in rv:
                print(
                    f"   {names.get(int(t[r['ref']]),t[r['ref']])}(t={t[r['ref']]:.0f}) -> {names.get(int(t[r['peak']]),'')}(t={t[r['peak']]:.0f})  d_eq={r['range_eq']:.2f}%"
                )
