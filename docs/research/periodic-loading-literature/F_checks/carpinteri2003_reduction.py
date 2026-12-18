"""Carpinteri, Spagnoli, Vantadori 2003 (FFEMS 26:515-522), p.517-519 Eqs. (7)-(13).

Checks [INFERRED]: (1) the VA reduction (peak/valley of N, retained C, Eq. 8b two-point amplitude per
rainflow reversal) against the CA definition Eq. (7) (MCC radius) on periodic paths; (2) damage
rule Eqs. (10)-(12) limits.
"""

import numpy as np


def mcc_radius(P):
    # minimum enclosing circle (2-D), brute force over pairs and triples (small point sets)
    P = np.unique(np.round(P, 12), axis=0)
    best = np.inf
    n = len(P)

    def ok(c, r):
        return np.all(np.linalg.norm(P - c, axis=1) <= r + 1e-9)

    for i in range(n):
        for j in range(i + 1, n):
            c = (P[i] + P[j]) / 2
            r = np.linalg.norm(P[i] - c)
            if r < best and ok(c, r):
                best = r
            for k in range(j + 1, n):
                A, B, C = P[i], P[j], P[k]
                d = 2 * (A[0] * (B[1] - C[1]) + B[0] * (C[1] - A[1]) + C[0] * (A[1] - B[1]))
                if abs(d) < 1e-12:
                    continue
                ux = (
                    (A @ A) * (B[1] - C[1]) + (B @ B) * (C[1] - A[1]) + (C @ C) * (A[1] - B[1])
                ) / d
                uy = (
                    (A @ A) * (C[0] - B[0]) + (B @ B) * (A[0] - C[0]) + (C @ C) * (B[0] - A[0])
                ) / d
                c = np.array([ux, uy])
                r = np.linalg.norm(A - c)
                if r < best and ok(c, r):
                    best = r
    return best


def reduce(N, C):
    """Peak/valley of N; between successive extrema keep the C maximising the two-point amplitude
    from the latest retained C (Eq. 8b), p.518. The first point is kept."""
    idx = (
        [0]
        + [i for i in range(1, len(N) - 1) if (N[i] - N[i - 1]) * (N[i + 1] - N[i]) < 0]
        + [len(N) - 1]
    )
    Ns, Cs = [N[idx[0]]], [C[idx[0]]]
    last = C[idx[0]]
    for a, b in zip(idx[:-1], idx[1:]):
        cand = C[a + 1 : b + 1]
        k = np.argmax(np.linalg.norm(cand - last, axis=1))
        last = cand[k]
        Ns.append(N[b])
        Cs.append(last)
    return np.array(Ns), np.array(Cs)


def periodic_va_amplitude(N1, C1, reps=6):
    """Repeat one period, reduce, take the last full cycle (two reversals: max->min->max) and
    return C*_a of each reversal: half distance between C* at the reversal end points (Eq. 8b)."""
    N = np.tile(N1, reps)
    C = np.tile(C1, (reps, 1))
    Ns, Cs = reduce(N, C)
    # in steady state, a convex single-loop path gives alternating max/min; use the last two reversals
    return [np.linalg.norm(Cs[-1] - Cs[-2]) / 2, np.linalg.norm(Cs[-2] - Cs[-3]) / 2]


t = np.linspace(0, 2 * np.pi, 721)[:-1]
print("Harmonic: N = sin(wt), C = (A cos(wt-ph), B sin(wt-ph)); MCC radius = max(A,B)")
for A, B, ph in [(1, 0.5, 0), (1, 0.5, np.pi / 4), (1, 0.5, np.pi / 2), (0.5, 1, 0), (1, 1, 0.3)]:
    N1 = np.sin(t)
    C1 = np.column_stack((A * np.cos(t - ph), B * np.sin(t - ph)))
    print(
        f"  A={A} B={B} ph={ph:.2f}: VA C*_a per reversal = "
        f"{np.round(periodic_va_amplitude(N1, C1), 4)}, Eq.7 MCC = {mcc_radius(C1[::8]):.4f}"
    )

print("Triangle shear path (Papadopoulos-type), N linear in time along the same polygon:")
V = np.array([[0, 0], [2, 0], [1, np.sqrt(3)]])
Nv = np.array([0.0, 1.0, 0.5])
s = np.linspace(0, 1, 50, endpoint=False)
C1 = np.vstack([V[i] + np.outer(s, V[(i + 1) % 3] - V[i]) for i in range(3)])
N1 = np.concatenate([Nv[i] + s * (Nv[(i + 1) % 3] - Nv[i]) for i in range(3)])
print(
    f"  VA C*_a = {np.round(periodic_va_amplitude(N1, C1), 4)}, half longest chord = 1.0, "
    f"MCC = {mcc_radius(V):.4f}"
)

# Damage rule, Eqs. (11)-(12), 10HNAP constants p.520
saf, taf, N0, ms, c = 252.3, 182.0, 1.282e6, 9.82, 0.5


def Dz(seq):
    return np.where(seq >= c * saf, (seq / saf) ** ms / (2 * N0), 0.0)


def q(seq):
    return 1 + 0.25 / ((1 - c) * saf) * (seq - saf)


for s_ in (0.5 * saf, saf, 1.2 * saf, 1.5 * saf):
    print(
        f"  seq={s_:.1f}: D_z={Dz(s_):.3e}, q={q(s_):.3f}, D_z^q={Dz(s_)**q(s_):.3e}, "
        f"reversals to D=1 (const amp) Miner={1/Dz(s_):.3e} nonlinear={1/Dz(s_)**q(s_):.3e}"
    )
print(
    "Fig.8 example: 15700 reversals, T0 = 184.32 s, Tcal = 121050 s -> D(T0) =",
    f"{184.32/121050:.4e}",
)
