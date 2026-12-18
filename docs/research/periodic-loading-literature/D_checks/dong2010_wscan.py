import numpy as np
from pdmr import Poly, pdmr, label
from dong2010_wb import V, order

target = ["A-C", "B-E", "F-FE", "D-F", "E-G", "G-H", "H-HC", "C-A"]
for w in [1.0, 0.75, 0.5, 0.4, 1 / 3, 0.3, 0.25, 0.2, 0.15, 0.1]:
    pts = np.array([[V[c][0], np.sqrt(w) * V[c][1]] for c in order])
    poly = Poly(pts)
    res = pdmr(poly)
    labs = [f"{label(c['sP'], order)}-{label(c['sQ'], order)}".split("@")[0] for c in res]
    bst = [
        poly.point(b) * [1, 1 / np.sqrt(w)]
        for c in res
        for a, b in c["exc"]
        if label(a, order) == "B"
    ]
    ok = sorted(labs) == sorted(target)
    print(
        f"w={w:.3f} Table4-topology={'YES' if ok else 'no '} B*={np.round(bst[0],5) if bst else None} labels={labs}"
    )
