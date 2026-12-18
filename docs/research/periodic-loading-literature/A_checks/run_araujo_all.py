import sys, numpy as np, multiprocessing as mp

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import check_araujo2011 as C
import math


def job(r):
    # replicate run() but save raw plane table
    test, f, t, sxa, txa, lam, beta = r
    from fractions import Fraction

    fr = Fraction(lam).limit_denominator(100)
    period = 2 * math.pi * fr.denominator
    tt = np.linspace(0, period, int(720 * fr.denominator * max(1.0, float(fr))), endpoint=False)
    sx = sxa * np.sin(tt)
    tx = txa * np.sin(lam * tt - math.radians(beta))
    angs = np.radians(np.arange(0, 180 + 1e-9, 1.0))
    rows = []
    for phi in angs:
        for th in angs:
            n = np.array(
                [math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)]
            )
            a = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < 0.9 else np.cross(n, [1.0, 0, 0])
            a /= np.linalg.norm(a)
            b = np.cross(n, a)
            tvec = np.stack([sx * n[0] + tx * n[1], tx * n[0], np.zeros_like(sx)], 1)
            sn = tvec @ n
            P = np.stack([tvec @ a, tvec @ b], 1)
            H = C.hull(P)
            c, rr = C.mcc_welzl(H)
            rows.append(
                (
                    phi,
                    th,
                    rr,
                    C.mrh_on(H, C.FINE).max(),
                    C.mrh_on(H, C.COARSE).max(),
                    sn.max(),
                    0.5 * (sn.max() - sn.min()),
                )
            )
    np.save(f"araujo_planes_{test:02d}.npy", np.array(rows))
    return test


if __name__ == "__main__":
    with mp.Pool(int(sys.argv[1])) as p:
        for t in p.imap_unordered(job, C.TABLE1):
            print("done", t, flush=True)
