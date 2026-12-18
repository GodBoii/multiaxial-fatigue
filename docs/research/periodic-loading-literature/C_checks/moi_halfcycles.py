"""Sensitivity of MOI ranges of the Sec.7 MWB half-cycles to unstated choices (INFERRED)."""

import sys

sys.path.insert(0, ".")
import numpy as np
from part1_enclosing import moi_polygon
from part2_mwb import e_space

A, B, C, D, E, F = [e_space(*h) for h in [(2, 2), (-2, 0), (2, 1), (-1, 2), (2, -2), (-2, -2)]]
Ep = E + 0.8444 * (F - E)
Dp = D + 0.9611 * (E - D)
Epp = E + 0.6092 * (F - E)


def moi_open(pts):
    return moi_polygon(np.array(pts), closed=False)[0]


def moi_traversed_only(pieces):
    # union of traversed pieces as a wire (jumps carry no mass)
    segs = []
    for pc in pieces:
        for a, b in zip(pc[:-1], pc[1:]):
            segs.append((np.array(a), np.array(b)))
    dp = np.array([np.linalg.norm(b - a) for a, b in segs])
    Cc = np.array([(a + b) / 2 for a, b in segs])
    p = dp.sum()
    c = (Cc * dp[:, None]).sum(0) / p
    I = sum(l * (l * l / 12 + np.sum((m - c) ** 2)) for l, m in zip(dp, Cc)) / p
    return 2 * np.sqrt(3 * I)


cases = {
    "A-B-E'-F (count 1)": ([A, B, Ep, F], [[A, B], [Ep, F]]),
    "B-C-D'-E-A (count 2)": ([B, C, Dp, E, A], [[B, C], [Dp, E]]),
    "C-D-E''-E' (count 3)": ([C, D, Epp, Ep], [[C, D], [Epp, Ep]]),
    "D-D' (count 4)": ([D, Dp], [[D, Dp]]),
    "E-E'' (count 5)": ([E, Epp], [[E, Epp]]),
    "F-A (count 6)": ([F, A], [[F, A]]),
    "full cycle A-B-E'-F-A": ([A, B, Ep, F, A], [[A, B], [Ep, F], [F, A]]),
}
print("%-26s %8s %10s %10s %10s" % ("count", "chord", "MOI_open", "MOI_closed", "MOI_trav"))
for k, (pts, pieces) in cases.items():
    chord = np.linalg.norm(pts[-1] - pts[0])
    print(
        "%-26s %8.4f %10.4f %10.4f %10.4f"
        % (
            k,
            chord,
            moi_open(pts),
            moi_polygon(np.array(pts[:-1] if np.allclose(pts[0], pts[-1]) else pts), True)[0],
            moi_traversed_only(pieces),
        )
    )
