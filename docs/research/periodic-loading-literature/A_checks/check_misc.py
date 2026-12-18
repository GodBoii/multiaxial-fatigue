"""Small closed-form checks: Araujo 2011 Fig. 12, Bernasconi Table 1 digits, polygon contrasts."""

import math, sys
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from geom import mcc, mrh, longest_chords, mcc_papadopoulos

a = 1.0
th = np.linspace(0, 2 * np.pi, 20000, endpoint=False)
circ = np.stack([np.cos(th), np.sin(th)], 1)
sq = np.array([[a, a], [-a, a], [-a, -a], [a, -a]])
print(
    "Fig12 circle: MCC",
    round(mcc(circ)[1], 6),
    " MRH",
    round(mrh(circ)[0], 6),
    " (paper sqrt2 a =",
    round(math.sqrt(2), 6),
    ")",
)
print(
    "Fig12 square side 2a: MCC",
    round(mcc(sq)[1], 6),
    " MRH",
    round(mrh(sq)[0], 6),
    " (paper 2a); ratio",
    round(mrh(sq)[0] / mrh(circ)[0], 4),
    "(paper: 41 % larger)",
)
print(
    "Fig12 square: axis-aligned rect hull = sqrt2 a ->",
    math.hypot(1, 1),
    "; minimum over phi of rect hull:",
    round(mrh(sq)[2], 6),
)
# ellipse: any orientation gives sqrt(A^2+B^2) (Araujo 2011 p.1096 citing [27])
A, B = 3.0, 1.0
el = np.stack([A * np.cos(th), B * np.sin(th)], 1) @ np.array(
    [[math.cos(0.3), math.sin(0.3)], [-math.sin(0.3), math.cos(0.3)]]
)
t_max, _, t_min = mrh(el)
print(
    "ellipse 3x1: MRH max",
    round(t_max, 6),
    " min over phi",
    round(t_min, 6),
    " sqrt(A^2+B^2)=",
    round(math.hypot(A, B), 6),
)
# equilateral triangle side s=1
tri = np.array([[0, 0], [1, 0], [0.5, math.sqrt(3) / 2]])
print(
    "equilateral triangle s=1: MCC",
    round(mcc_papadopoulos(tri)[1], 6),
    " LC/2",
    round(longest_chords(tri)[0] / 2, 6),
    " MRH",
    round(mrh(tri)[0], 6),
)
# Bernasconi Table 1 more digits
T = 2 * math.pi
for n in (30, 60, 120):
    t = np.arange(n) * T / n
    P = np.stack([100 * np.sin(t), 100 * np.sin(2 * t - math.pi / 4)], 1)
    c, r = mcc(P)
    print(f"Bernasconi T1 n={n}: tau_a={r:.7f} |tau_m|={np.linalg.norm(c):.7f}")
