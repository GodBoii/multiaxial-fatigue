import numpy as np, importlib.util

spec = importlib.util.spec_from_file_location("m", "carpinteri2003_reduction.py")
src = open("carpinteri2003_reduction.py").read().split("t = np.linspace")[0]
ns = {}
exec(src, ns)
t = np.linspace(0, 2 * np.pi, 721)[:-1]
for A, B, ph in [(1, 0.5, np.pi / 2), (0.5, 1, 0.0)]:
    out = []
    for s0 in (0, 90, 200, 400, 600):
        tt = np.roll(t, -s0)
        N1 = np.sin(tt)
        C1 = np.column_stack((A * np.cos(tt - ph), B * np.sin(tt - ph)))
        out.append(np.round(sorted(ns["periodic_va_amplitude"](N1, C1)), 3).tolist())
    print(A, B, round(ph, 2), out)
