"""Reproduction checks for Meggiolaro & Castro 2012, Part II (IJF 42:194-206).

Implements the Modified Wang-Brown (MWB) count literally from Sec. 6 and Fig. 15 (p.203-204),
for a periodic history of n points (P_{n+1} = P_1).
"""

import itertools
import numpy as np

NU_BAR = 0.4


def e_space(eps, gam, nu=NU_BAR):
    """Eq. (16): (e1, e3) = (eps_x, gamma_xy*sqrt3/(2(1+nu))) under sigma_y = sigma_z = 0."""
    return np.array([eps, gam * np.sqrt(3) / (2 * (1 + nu))])


def stewart_alpha(a, b, c, p):
    """Eq. (15): roots of a^2 al^2 + (c^2-b^2-a^2) al + (b^2-p^2) = 0; smallest in [0,1]."""
    B = a * a + b * b - c * c
    disc = B * B - 4 * a * a * (b * b - p * p)
    disc = max(disc, 0.0)
    roots = sorted([(B - np.sqrt(disc)) / (2 * a * a), (B + np.sqrt(disc)) / (2 * a * a)])
    valid = [r for r in roots if -1e-12 <= r <= 1 + 1e-12]
    return (min(valid) if valid else None), roots


def choose_p1(P, mode="mwb"):
    """Rule 1. mwb: longest-chord pair, then larger norm.  wb: largest norm (original WB rule 1)."""
    n = len(P)
    if mode == "wb":
        norms = np.linalg.norm(P, axis=1)
        return int(np.argmax(norms))
    L = max(np.linalg.norm(P[i] - P[j]) for i, j in itertools.combinations(range(n), 2))
    cand = set()
    for i, j in itertools.combinations(range(n), 2):
        if abs(np.linalg.norm(P[i] - P[j]) - L) < 1e-12:
            cand |= {i, j}
    cand = sorted(cand)
    norms = [np.linalg.norm(P[k]) for k in cand]
    m = max(norms)
    ties = [k for k, v in zip(cand, norms) if abs(v - m) < 1e-12]
    return ties[0]  # M&C give no tie rule: first in original order (INFERRED choice)


def mwb(P_orig, start=None, mode="mwb", log=False):
    P0 = np.asarray(P_orig, float)
    s = choose_p1(P0, mode) if start is None else start
    P = np.roll(P0, -s, axis=0)
    n = len(P)
    Pe = np.vstack([P, P[:1]])  # P_{n+1} = P_1 ; 0-based: Pe[i] is P_{i+1}
    alpha = -np.ones(n)  # alpha[i] belongs to segment Pe[i] -> Pe[i+1]
    counts = []
    trace = []
    pt = lambda j, a: Pe[j] + a * (Pe[j + 1] - Pe[j])
    for i in range(n):
        path = [("P", i)]
        if alpha[i] >= 0:
            path.append(("on", i, alpha[i]))
            stop = pt(i, alpha[i])
            alpha[i] = 0
            counts.append(dict(start=i, path=path, stop=stop))
            continue
        alpha[i] = 0
        j = i
        k = i
        stop = None
        while True:
            j += 1
            if j > n - 1:  # no more segments: the count stops at P_{k+1}
                stop = Pe[k + 1]
                path.append(("P", k + 1))
                break
            pi = Pe[i]
            if np.linalg.norm(Pe[j + 1] - pi) >= np.linalg.norm(Pe[k + 1] - pi) - 1e-12:
                a = np.linalg.norm(Pe[j + 1] - Pe[j])
                b = np.linalg.norm(Pe[j] - pi)
                c = np.linalg.norm(Pe[j + 1] - pi)
                p = np.linalg.norm(Pe[k + 1] - pi)
                al, roots = stewart_alpha(a, b, c, p)
                trace.append(dict(count=i, seg=j, a=a, b=b, c=c, p=p, roots=roots, alpha=al))
                if alpha[j] >= 0:  # segment partially counted before
                    if alpha[j] > al:
                        path += [("P", k + 1), ("on", j, al), ("on", j, alpha[j])]
                        stop = pt(j, alpha[j])
                        alpha[j] = al
                        break
                    else:
                        path.append(("P", k + 1))
                        stop = Pe[k + 1]
                        break
                path += [("P", k + 1), ("on", j, al)]
                alpha[j] = al
                if abs(alpha[j] - 1.0) < 1e-12:
                    alpha[j] = -1
                k = j
        counts.append(dict(start=i, path=path, stop=stop))
    return P, counts, trace, alpha


def fmt_path(path, P):
    out = []
    for item in path:
        if item[0] == "P":
            out.append("P%d" % (item[1] + 1))
        else:
            out.append("P%d+%.4f(P%d-P%d)" % (item[1] + 1, item[2], item[1] + 2, item[1] + 1))
    return " -> ".join(out)


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("== Sec. 7 example (p.204-205): blocks (eps,gam)% ==")
    hist = [(2, 1), (-1, 2), (2, -2), (-2, -2), (2, 2), (-2, 0)]  # Sec.4/7 order C,D,E,F,A,B
    print("e3 factor sqrt3/(2*1.4) =", np.sqrt(3) / 2.8, "(paper 0.6186)")
    P0 = np.array([e_space(*h) for h in hist])
    print("projected:", P0)
    P, counts, trace, alpha = mwb(P0)
    print("P1..P6:", P)
    print("|P1|,|P6| =", np.linalg.norm(P[0]), np.linalg.norm(P[5]), "(paper 2.3517)")
    print("longest chord |P1-P6| =", np.linalg.norm(P[0] - P[5]), "(paper 4.7035)")
    for t in trace:
        print(
            "count from P%d, seg P%d-P%d: a=%.4f b=%.4f c=%.4f p=%.4f roots=%s -> alpha=%.4f"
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
        print("count %d: %s ; stop = %s" % (c["start"] + 1, fmt_path(c["path"], P), c["stop"]))
    print("final alphas:", alpha, "(paper: all zero)")
    print("P5' =", P[4] + 0.8444 * (P[5] - P[4]), "paper (-1.3776,-1.2372)")
    print("P4' =", P[3] + 0.9611 * (P[4] - P[3]), "paper (1.8834,-1.1410)")
    print("P5'' =", P[4] + 0.6092 * (P[5] - P[4]), "paper (-0.4370,-1.2372)")

    print("\n== Fig. 12 triangle (p.202), e1-e3 in % ==")
    tri = np.array([[0.8, 0.0], [0.0, 0.6], [0.0, -0.5]])
    for order in (tri, tri[::-1]):
        for mode in ("wb", "mwb"):
            P, counts, _, _ = mwb(order, mode=mode)
            ranges = []
            for c in counts:
                st = P[c["start"]]
                ranges.append(round(float(np.linalg.norm(c["stop"] - st)), 4))
            print(mode, "order", order.tolist(), "start", P[0], "count chord lengths:", ranges)

    print("\n== Sec. 4 (M&C description of Wang-Brown) interpolations, gamma-eps plane ==")
    rel = lambda e, g, e0, g0: np.sqrt((e - e0) ** 2 + 3 * ((g - g0) / (2 + 2 * NU_BAR)) ** 2)
    from scipy.optimize import brentq

    A = (2, 2)
    B = (-2, 0)
    C = (2, 1)
    D = (-1, 2)
    rB = rel(*B, *A)
    a1 = brentq(lambda a: rel(2 - 4 * a, -2, *A) - rB, 0, 1)
    print(
        "eRMises(B|A)=%.4f (4.19)  alpha=%.4f (0.844)  B'=(%.4f,-2) (-1.378)" % (rB, a1, 2 - 4 * a1)
    )
    rC = rel(*C, *B)
    a2 = brentq(lambda a: rel(-1 + 3 * a, 2 - 4 * a, *B) - rC, 0.5, 1)
    print(
        "eRMises(C|B)=%.4f (4.05)  alpha=%.4f (0.961)  C'=(%.4f,%.4f) (1.883,-1.844)"
        % (rC, a2, -1 + 3 * a2, 2 - 4 * a2)
    )
    rD = rel(*D, *C)
    a3 = brentq(lambda a: rel(2 - 4 * a, -2, *C) - rD, 0, 1)
    print(
        "eRMises(D|C)=%.4f (3.06)  alpha=%.4f (0.609)  D'=(%.4f,-2) (-0.437)" % (rD, a3, 2 - 4 * a3)
    )
    print("C-D-D'-B': d_eps = 2-(%.3f) = %.3f (3.378)" % (2 - 4 * a1, 2 - (2 - 4 * a1)))
    print("D-C': d_eps=%.3f (2.883) d_gam=%.3f (3.844)" % (-1 + 3 * a2 + 1, 2 - (2 - 4 * a2)))
    print("E-D': d_eps=%.3f (2.437)" % (2 - (2 - 4 * a3)))

    print("\n== Sec. 2 biaxial example (p.196-197), E=200 GPa, nu=1/3 ==")
    S = np.array([(0, 0), (300, -300), (-100, -360), (400, 120), (0, 0)], float)
    E, nu = 200e3, 1 / 3
    ex = (S[:, 0] - nu * S[:, 1]) / E * 1e3
    ey = (S[:, 1] - nu * S[:, 0]) / E * 1e3
    print("eps_x e-3:", ex, " paper {0,2,0.1,1.8,0}")
    print("eps_y e-3:", ey, " paper {0,-2,-1.63,-0.067,0}")
    sDp = 300 + (2 - 1.8) / (2 - 0.1) * (-100 - 300)
    print("sigma_x at D' =", sDp, "(258)")
    print(
        "SWT x: AB %.3f BCC'E %.3f DC' %.3f | reverse EDD'B %.3f DC %.3f CD' %.3f BA %.3f"
        % (
            300 * 2e-3 / 2,
            300 * 2e-3 / 2,
            400 * 1.7e-3 / 2,
            400 * 2e-3 / 2,
            400 * 1.7e-3 / 2,
            sDp * 1.7e-3 / 2,
            300 * 2e-3 / 2,
        ),
        "(0.3,0.3,0.34|0.4,0.34,0.22,0.3)",
    )
    print(
        "SWT y: BCDE %.3f (0.12); stress-rainflow CD %.4f (0.094)"
        % (120 * 2e-3 / 2, 120 * (ey[3] - ey[2]) * 1e-3 / 2)
    )
