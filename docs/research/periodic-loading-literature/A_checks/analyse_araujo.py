"""Critical plane (Eqs. 14-16) and EI (Eq. 13) from the saved plane tables of check_araujo2011."""

import sys, numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from check_araujo2011 import TABLE1, STATED

FIG9 = {  # approximate values read from Fig. 9 (MCC, MRH), +-3 MPa
    1: (181, 181),
    2: (181, 181),
    3: (181, 181),
    4: (182, 182),
    5: (174, 174),
    6: (170, 171),
    7: (155, 160),
    8: (129, 161),
    9: (162, 162),
    10: (152, 159),
    11: (180, 222),
    12: (127, 157),
    13: (126, 156),
    14: (303, 352),
    15: (320, 365),
    16: (178, 215),
    17: (204, 226),
    18: (144, 178),
    19: (138, 169),
    20: (137, 164),
    21: (137, 170),
}
FIG10 = {  # approximate EI read from Fig. 10 (MCC, MRH), +-0.5 (a) / +-1.5 (b)
    1: (-0.7, -0.7),
    2: (1.4, 1.4),
    3: (5.3, 5.3),
    4: (8.0, 8.0),
    5: (1.8, 1.8),
    6: (2.7, 2.7),
    7: (1.0, -0.2),
    8: (2.7, 0.5),
    9: (-0.1, -0.1),
    10: (-2.3, -0.7),
    11: (-6, 4.5),
    12: (28.4, -2.9),
    13: (26, -2.2),
    14: (10, 4),
    15: (11, 7.5),
    16: (15, 6.5),
    17: (12, 8),
    18: (7, -2.5),
    19: (3, -3.5),
    20: (13.5, -1.5),
    21: (3.5, -6),
}
tol = float(sys.argv[1]) if len(sys.argv) > 1 else 0.01
print(f"tolerance {tol}")
for r in TABLE1:
    test, f, t = r[0], r[1], r[2]
    try:
        R = np.load(f"araujo_planes_{test:02d}.npy")
    except FileNotFoundError:
        continue
    kap, lam = t - f / 2, t
    out = []
    for name, col in (("MCC", 2), ("MRH", 3), ("MRH10", 4)):
        ta = R[:, col]
        cand = ta >= (1 - tol) * ta.max()
        k = np.flatnonzero(cand)[np.argmax(R[cand, 5])]
        ei = 100 * (R[k, col] + kap * R[k, 5] / R[k, col] - lam) / lam
        out.append(f"{name} tmax {ta.max():6.1f} tc {R[k,col]:6.1f} sn {R[k,5]:6.1f} EI {ei:+6.2f}")
    print(
        f"T{test:2d} "
        + " | ".join(out)
        + f" || Fig9 {FIG9[test]} Fig10 {FIG10[test]}"
        + (f" STATED {STATED[test]}" if test in STATED else "")
    )
