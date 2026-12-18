"""Wang-Brown (1996, Part 1) multiaxial reversal counting, literal reading of Eqs (3)-(5).

Variant 'eq5'  : a fragment that starts at a fall from the running record ends where the
                 relative curve regains the record level (Eq. 5 partition, text p.368).
Variant 'peak' : the *first* fall fragment of a block is extended to the time of the block
                 peak (what Fig. 3 seems to show for curve B'GHI); others as 'eq5'.
"""

import numpy as np


def eps_eq(ex, ey, ez, gxy, gyz, gzx, nu_p):
    # Eq. (3), Part 1 p.368; engineering shear strains
    return np.sqrt(
        (ex - ey) ** 2 + (ey - ez) ** 2 + (ez - ex) ** 2 + 1.5 * (gxy**2 + gyz**2 + gzx**2)
    ) / (np.sqrt(2) * (1 + nu_p))


def eq_tt(de, dg, nu_p):
    # tension-torsion thin tube: ex=e, ey=ez=-nu' e, gxy=g
    return eps_eq(de, -nu_p * de, -nu_p * de, dg, 0 * dg, 0 * dg, nu_p)


def count(t, e, g, nu_p, variant="eq5", tol=1e-12, step=1, close=False):
    n = len(t)
    E0 = eq_tt(e, g, nu_p)
    a = int(np.argmax(E0))  # first major turning point (first index on ties)
    idx = np.r_[np.arange(a, n), np.arange(0, a)] if a else np.arange(n)
    # NOTE: rotation of a closed periodic history; if last sample == first sample we keep both
    if close:  # periodic: last sample != first; close the loop back to A
        idx = np.r_[idx, idx[0]]
    blocks = [(list(idx), 0)]
    out = []
    while blocks:
        blk, level = blocks.pop(0)
        if len(blk) < 2:
            continue
        ref = blk[0]
        r = eq_tt(e[blk] - e[ref], g[blk] - g[ref], nu_p)
        kpk = int(np.argmax(r))
        if r[kpk] <= tol:
            continue
        # reversal = record-breaking points up to the peak (Eq. 5)
        rec = [0]
        frags = []
        runmax = 0.0
        k = 1
        first = True
        while k <= kpk:
            if r[k] > runmax + tol:
                runmax = r[k]
                rec.append(k)
                k += 1
            else:
                start = k - 1  # last record point = reference of fragment
                j = k
                while j <= kpk and r[j] <= runmax + tol:
                    j += 1
                end = j - 1  # last non-record point
                if (variant == "peak" and first) or (variant == "fig" and first and level == 0):
                    frags.append(([blk[i] for i in range(start, kpk + 1)], level + 1))
                else:
                    frags.append(([blk[i] for i in range(start, end + 1)], level + 1))
                first = False
                k = j
        tail = [blk[i] for i in range(kpk, len(blk))]
        if len(tail) > 1:
            frags.append((tail, level + 1))
        out.append(dict(ref=ref, peak=blk[kpk], range_eq=float(r[kpk]), n_pts=len(rec)))
        blocks.extend(frags)
    return out
