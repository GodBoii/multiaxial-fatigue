"""Is the MWB count invariant to inserting a collinear (non-reversal) vertex? (INFERRED check)"""

import sys

sys.path.insert(0, ".")
import numpy as np
from part2_mwb import mwb, e_space

hist = [(2, 1), (-1, 2), (2, -2), (-2, -2), (2, 2), (-2, 0)]
P0 = np.array([e_space(*h) for h in hist])


def summary(P0, start):
    P, counts, _, _ = mwb(P0, start=start)
    out = []
    for c in counts:
        L = np.linalg.norm(c["stop"] - P[c["start"]])
        if L > 1e-9:
            out.append(
                (tuple(np.round(P[c["start"]], 4)), tuple(np.round(c["stop"], 4)), round(L, 4))
            )
    return sorted(out)


base = summary(P0, 4)
print("base:", base)
for seg in range(6):
    for t in (0.25, 0.5):
        Q = list(P0)
        mid = P0[seg] + t * (P0[(seg + 1) % 6] - P0[seg])
        Q.insert(seg + 1, mid)
        Q = np.array(Q)
        start = 4 if seg + 1 > 4 else 5
        s = summary(Q, start)
        same = s == base
        print("insert on seg %d at t=%.2f: %s" % (seg, t, "same" if same else "DIFFERENT"))
        if not same:
            print("   ", s)
