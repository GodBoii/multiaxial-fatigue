import sys

sys.path.insert(0, ".")
import numpy as np
from part2_mwb import mwb, e_space, fmt_path

hist = [(2, 1), (-1, 2), (2, -2), (-2, -2), (2, 2), (-2, 0)]
lab = "CDEFAB"
P0 = np.array([e_space(*h) for h in hist])
for s in (4, 3):
    P, counts, trace, alpha = mwb(P0, start=s)
    names = [lab[(s + i) % 6] for i in range(6)] + [lab[s]]
    print("start", lab[s], "P1..P6 =", names[:6])
    print(" |P1-P6| =", np.linalg.norm(P[0] - P[5]).round(4))
    for t in trace:
        print(
            "  count P%d seg P%d-P%d a=%.4f b=%.4f c=%.4f p=%.4f roots=%s alpha=%.4f"
            % (
                t["count"] + 1,
                t["seg"] + 1,
                t["seg"] + 2,
                t["a"],
                t["b"],
                t["c"],
                t["p"],
                np.round(t["roots"], 4),
                t["alpha"],
            )
        )
    for c in counts:
        txt = fmt_path(c["path"], P)
        for k in range(7, 0, -1):
            txt = txt.replace("P%d" % k, names[k - 1])
        print("  count from %s: %s ; stop=%s" % (names[c["start"]], txt, np.round(c["stop"], 4)))
    print(
        "  P5'=",
        np.round(P[4] + 0.8444 * (P[5] - P[4]), 4),
        "P4'=",
        np.round(P[3] + 0.9611 * (P[4] - P[3]), 4),
        "P5''=",
        np.round(P[4] + 0.6092 * (P[5] - P[4]), 4),
    )
    print("  alphas", alpha)
