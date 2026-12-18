import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
sys.path.insert(0, "/home/user/multiaxial-fatigue/src")
import numpy as np
from wb_count import count
from multifat.history.rainflow import rainflow

rng = np.random.default_rng(1)
n5 = nf = bad = 0
for trial in range(200):
    x = np.round(rng.normal(size=12) * 4)  # one period, integer turning points
    # make it piecewise linear with half-integer resolution so crossings fall on samples
    xc = np.r_[x, x[0]]
    tt = np.linspace(0, len(x), len(x) * 400 + 1)[:-1]
    xe = np.interp(tt, np.arange(len(xc)), xc)
    for v in ("eq5", "fig"):
        rv = count(tt, xe, 0 * xe, 0.5, v, close=True, tol=1e-9)
        wb = sorted(round(r["range_eq"], 2) for r in rv if r["range_eq"] > 0.05)
        if v == "eq5":
            res_eq5 = wb
        else:
            res_fig = wb
    cyc = rainflow(x, residue="rearrange")
    rf = sorted(sum([[round(c.span, 2)] * int(round(2 * c.count)) for c in cyc], []))
    rf = [float(v) for v in rf]
    ok5 = np.allclose(rf, res_eq5, atol=0.05) if len(rf) == len(res_eq5) else False
    okf = np.allclose(rf, res_fig, atol=0.05) if len(rf) == len(res_fig) else False
    n5 += ok5
    nf += okf
    if not ok5 and bad < 3:
        bad += 1
        print("x=", x.astype(int).tolist(), rf, res_eq5)
print("eq5 agrees with rainflow", n5, "/200 ; fig variant agrees", nf, "/200")
