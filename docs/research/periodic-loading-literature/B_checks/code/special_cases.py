import sys

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np
from wb_count import count

nu = 0.5


def show(name, e, g, variant="eq5"):
    t = np.arange(len(e))
    rv = count(t, e, g, nu, variant)
    print(name, len(rv), [(int(r["ref"]), int(r["peak"]), round(r["range_eq"], 4)) for r in rv])


# circle in (eps, gamma/sqrt3): eq strain constant -> tie everywhere
th = np.linspace(0, 2 * np.pi, 721)
show("circle R=1", np.cos(th), np.sqrt(3) * np.sin(th))
# box path, corners (+-1, +-sqrt3)
V = np.array(
    [[1, np.sqrt(3)], [-1, np.sqrt(3)], [-1, -np.sqrt(3)], [1, -np.sqrt(3)], [1, np.sqrt(3)]]
)
s = np.linspace(0, 1, 101)[:-1]
P = np.vstack([V[k] + (V[k + 1] - V[k]) * s[:, None] for k in range(4)] + [V[:1]])
show("box", P[:, 0], P[:, 1])
# uniaxial history vs rainflow
x = np.array([0, 5, -3, 2, -4, 4, -1, 3, -5, 0.0])
tt = np.linspace(0, len(x) - 1, (len(x) - 1) * 20 + 1)
xe = np.interp(tt, np.arange(len(x)), x)
show("uniaxial", xe, 0 * xe)
sys.path.insert(0, "/home/user/multiaxial-fatigue/src")
from multifat.history.rainflow import rainflow
import inspect

print(inspect.signature(rainflow))
try:
    cyc = rainflow(x, closed=True)
    print("rainflow closed:", [(round(c.range, 3), c.count) for c in cyc])
except Exception as ex:
    print("rf err", ex)
