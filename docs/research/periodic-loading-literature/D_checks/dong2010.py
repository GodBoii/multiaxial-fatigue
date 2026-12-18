"""Reproduction checks for Dong, Wei & Hong (2010)."""

import numpy as np
from pdmr import Poly, pdmr, label

print("=== 4.1.1 ASTM example (Fig. 6/7, Table 2 p.726); values read from Fig. 6 ===")
names = list("ABCDEFGHI")
vals = [-2, 1, -3, 5, -1, 3, -4, 4, -2]
res = pdmr(Poly(np.array(vals, float)[:, None]))
tab = {}
for c in res:
    print(
        f"  0.5  range {c['range']:.0f}  {label(c['sP'], names)}-{label(c['sQ'], names)}  path {c['real']:.0f}"
    )
    tab[round(c["range"])] = tab.get(round(c["range"]), 0) + 0.5
print("  histogram:", dict(sorted(tab.items(), reverse=True)))
assert tab == {9: 0.5, 8: 1.0, 6: 0.5, 4: 1.5, 3: 0.5}, tab
print("  Table 2: 9:0.5 8:1.0 6:0.5 4:1.5 3:0.5 -> REPRODUCED")

# generic comparison PDMR vs ASTM 3-point on random 1-D sequences (half cycles, no rearrangement)
import random


def astm(x):
    out = []
    stk = []
    for v in x:
        stk.append(v)
        while len(stk) >= 3:
            X = abs(stk[-1] - stk[-2])
            Y = abs(stk[-2] - stk[-3])
            if X < Y:
                break
            if len(stk) == 3:
                out.append((Y, 0.5))
                stk.pop(0)
            else:
                out.append((Y, 1.0))
                del stk[-3:-1]
    for k in range(len(stk) - 1):
        out.append((abs(stk[k + 1] - stk[k]), 0.5))
    h = {}
    for r, c in out:
        h[round(r, 9)] = h.get(round(r, 9), 0) + c
    return h


random.seed(1)
bad = 0
for trial in range(300):
    n = random.randint(3, 25)
    x = [random.uniform(-10, 10)]
    for _ in range(n):  # alternate to make reversals
        x.append(x[-1] + (1 if len(x) % 2 else -1) * random.uniform(0.1, 10))
    h1 = astm(x)
    h2 = {}
    for c in pdmr(Poly(np.array(x)[:, None])):
        h2[round(c["range"], 9)] = h2.get(round(c["range"], 9), 0) + 0.5
    if h1 != h2:
        bad += 1
print(
    f"  PDMR vs ASTM E1049 3-point on 300 random 1-D sequences: {300-bad} identical, {bad} different"
)

print("\n=== 4.2.1 Paths I and J (Fig. 9, Table 3 p.728); geometry INFERRED (no numbers given) ===")
# Path I: isosceles triangle, apex A at origin, B upper right, C lower right, A->B->C->A
I = Poly([[0, 0], [2, 1], [2, -1], [0, 0]])
J = Poly([[0, 0], [2, 1], [2, 0], [0, 0]])
for nm, poly, nn in [("I", I, "ABCA"), ("J", J, "ABCA")]:
    print(f"  Path {nm}:")
    for c in pdmr(poly):
        print(
            f"    0.5 {label(c['sP'], nn)}-{label(c['sQ'], nn)} range {c['range']:.4f} path(arc) {c['len_arc']:.4f}"
            f" path(chord) {c['len_chord']:.4f} excursions {[(label(a,nn),label(b,nn)) for a,b in c['exc']]}"
        )

print(
    "\n=== 4.2.2 Eqs. (10)-(12), (15): sinusoid sigma=s0 sin, sqrt(b) tau = sqrt(b) t0 sin(.+d) ==="
)
from scipy.special import ellipe


def semi_axes_numeric(s0, t0, d, beta):
    th = np.linspace(0, 2 * np.pi, 200001)
    x = np.c_[s0 * np.sin(th), np.sqrt(beta) * t0 * np.sin(th + d)]
    r = np.linalg.norm(x, axis=1)
    return r.max(), r.min(), x


for s0, t0, ddeg in [(1, 1, 30), (1, 1, 90), (2, 0.7, 60), (1, 1 / np.sqrt(3), 90)]:
    beta = 3.0
    d = np.radians(ddeg)
    S = s0**2 + 3 * t0**2
    A = np.sqrt(
        6
        * s0**2
        * t0**2
        * np.sin(d) ** 2
        / (S - np.sqrt(max(S**2 - 12 * s0**2 * t0**2 * np.sin(d) ** 2, 0.0)))
    )
    B = np.sqrt(
        6
        * s0**2
        * t0**2
        * np.sin(d) ** 2
        / (S + np.sqrt(max(S**2 - 12 * s0**2 * t0**2 * np.sin(d) ** 2, 0.0)))
    )
    a_n, b_n, x = semi_axes_numeric(s0, t0, d, beta)
    D = np.sqrt(A**2 + B**2)
    e2 = 1 - (B / A) ** 2
    dS15 = (
        2 * A * ellipe(e2)
    )  # Eq. (15) with e = sqrt(1 - B^2/A^2) (INFERRED: e not defined in paper)
    # PDMR on a 2000-gon of the ellipse, period rotated to start at a major vertex
    th = np.linspace(0, 2 * np.pi, 4001)
    k0 = np.argmax(np.linalg.norm(x, axis=1))
    th0 = np.linspace(0, 2 * np.pi, 200001)[k0]
    pts = np.c_[s0 * np.sin(th + th0), np.sqrt(beta) * t0 * np.sin(th + th0 + d)]
    res = pdmr(Poly(pts))
    res_s = sorted(res, key=lambda c: -c["range"])
    # PDMR on same polygon but starting at theta=0 (Eq. 9 phase origin)
    pts0 = np.c_[s0 * np.sin(th), np.sqrt(beta) * t0 * np.sin(th + d)]
    res0 = sorted(pdmr(Poly(pts0)), key=lambda c: -c["range"])
    print(
        f"  s0={s0} t0={t0:.4f} d={ddeg}: Eq10 A={A:.5f} (num {a_n:.5f}), Eq11 B={B:.5f} (num {b_n:.5f}),"
        f" Eq12 D={D:.5f} vs sqrt(s0^2+3t0^2)={np.sqrt(S):.5f}"
    )
    print(
        f"     Eq15 dS=2A E(e)={dS15:.5f}; PDMR polygon from major vertex: "
        + ", ".join(f"[{c['range']:.4f}, path {c['real']:.4f}]" for c in res_s)
    )
    print(
        f"     PDMR polygon from theta=0: "
        + ", ".join(f"[{c['range']:.4f}, path {c['real']:.4f}]" for c in res0)
    )
