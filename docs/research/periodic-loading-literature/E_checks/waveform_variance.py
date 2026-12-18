"""Susmel-Tovo 2011 Eq.(8)/(11): equivalent amplitude sqrt(2 Var). Sinusoid -> A (stated p.1059-1060);
triangle/trapezoid -> differs (inferred). Also: variance of a polygonal path depends on segment durations.
"""

import numpy as np

t = np.linspace(0, 1, 1_000_001)[:-1]
A = 100.0
sine = A * np.sin(2 * np.pi * t)
tri = A * (2 / np.pi) * np.arcsin(np.sin(2 * np.pi * t))
sq = A * np.sign(np.sin(2 * np.pi * t))
for name, x in [("sine", sine), ("triangle", tri), ("square", sq)]:
    print(f"{name:9s} half-range={(x.max()-x.min())/2:7.2f}  sqrt(2Var)={np.sqrt(2*x.var()):7.2f}")


# same vertex set (0 -> A -> -A -> 0), different dwell: 80% of the period on the rising segment
def poly(ts, vs, n=1_000_000):
    tt = np.linspace(0, 1, n, endpoint=False)
    return np.interp(tt, ts, vs)


x1 = poly([0, 0.25, 0.75, 1], [0, A, -A, 0])
x2 = poly([0, 0.1, 0.2, 1], [0, A, -A, 0])
for name, x in [("equal-rate", x1), ("skewed timing", x2)]:
    print(
        f"{name:13s} same vertices: half-range={(x.max()-x.min())/2:6.2f} sqrt(2Var)={np.sqrt(2*x.var()):6.2f} mean={x.mean():6.2f}"
    )
