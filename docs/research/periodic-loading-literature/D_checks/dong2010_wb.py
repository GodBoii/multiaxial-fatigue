"""Dong 2010 Sec. 4.2.3, Fig. 12/13, Table 4 (Wang-Brown example), vertices digitised from Fig. 12b
(pixel reading of the printed figure, about +-0.0003 strain)."""

import numpy as np
from pdmr import Poly, pdmr, label

V = {
    "A": (0.00992, 0.01385),
    "B": (-0.0100, 0.0),
    "D": (0.00805, 0.00640),
    "F": (0.0, 0.0135),
    "E": (0.00992, -0.00675),
    "G": (-0.00568, 0.0),
    "H": (0.0, -0.00738),
    "C": (-0.00932, -0.01356),
}
order = "ABDFEGHCA"  # time order from Fig. 12a
fig_Bstar, fig_Dstar = (-0.00534, -0.01085), (0.00780, -0.00248)
print("Table 4 (paper): A-C (AB+BB*+B*C), C-A, B-E (BD+DD*+D*E), F-D, D-F, E-G, G-H, H-B ; all 0.5")
for wg, name in [
    (1.0, "unweighted eps-gamma (text: 'mapped on a eps-gamma strain plane')"),
    (1 / 3, "von Mises strain weight gamma^2/3 (INFERRED from B* position)"),
]:
    pts = np.array([[V[c][0], np.sqrt(wg) * V[c][1]] for c in order])
    poly = Poly(pts)
    res = pdmr(poly)
    print(f"\n-- weight on gamma^2 = {wg:.4f}: {name}")
    for c in res:
        ex = [
            (label(a, order), label(b, order), np.round(poly.point(b) * [1, 1 / np.sqrt(wg)], 5))
            for a, b in c["exc"]
        ]
        print(
            f"   0.5 {label(c['sP'], order)}-{label(c['sQ'], order)} range {c['range']:.5f} "
            f"path_arc {c['len_arc']:.5f} path_chord {c['len_chord']:.5f} PTPs {ex}"
        )
    print(f"   figure B* ~ {fig_Bstar}, D* ~ {fig_Dstar}")

print("\n-- sensitivity to the start vertex of the closed period (weight 1/3) --")
cyc = order[:-1]
for k in range(len(cyc)):
    o = cyc[k:] + cyc[:k] + cyc[k]
    pts = np.array([[V[c][0], np.sqrt(1 / 3) * V[c][1]] for c in o])
    res = pdmr(Poly(pts))
    rr = sorted([round(c["range"], 5) for c in res], reverse=True)
    print(f"   start {o[0]}: n_half={len(res)} ranges={rr}")
