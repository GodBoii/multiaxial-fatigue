"""Reproduce Langlais, Vogel & Chase (2003) IJF 25:641-647, worked examples of Figs. 2 and 3
(stack states Eqs. (1)-(17)), with Algorithm 1 (3-point rainflow on the counting channel) +
Algorithm 2 (merge auxiliary min/max of a discarded non-reversal) + Algorithm 3 (merge on cycle
completion).

Index convention: the paper prints Algorithm 2 with stk_{i-2} <- (stk_{i-2}, stk_{i-1}) and line 6
of Algorithm 1 as (New - stk_i)(stk_i - stk_i) >= 0. Both are inconsistent with the worked example
(p.644 step 3: "the maximum stress of sample 0 (stk0) is assigned the maximum value of the stress at
samples 0 and 1. Sample 1 is then removed"). We implement the worked-example reading:
the popped top entry stk_i is merged into stk_{i-1}; line 6 tests (New - stk_i)(stk_i - stk_{i-1}).
"""


def count(samples, log=None):
    """samples: list of (eps, sigma). Returns list of cycles (range, smax, smin, entries)."""
    stk = []  # entries: dict(eps, smax, smin, id)
    cycles = []

    def push(s, k):
        stk.append(dict(eps=s[0], smax=s[1], smin=s[1], id=k))

    it = iter(enumerate(samples))
    k, s = next(it)
    push(s, k)
    for k, s in it:
        new = s
        if len(stk) > 1:
            if (new[0] - stk[-1]["eps"]) * (stk[-1]["eps"] - stk[-2]["eps"]) >= 0:
                # Algorithm 2 (worked-example indices): merge popped top into predecessor
                stk[-2]["smax"] = max(stk[-2]["smax"], stk[-1]["smax"])
                stk[-2]["smin"] = min(stk[-2]["smin"], stk[-1]["smin"])
                stk.pop()
        push(new, k)
        if log is not None:
            log.append(("push", k, [dict(e) for e in stk]))
        if len(stk) > 2:
            X = abs(stk[-1]["eps"] - stk[-2]["eps"])
            Y = abs(stk[-2]["eps"] - stk[-3]["eps"])
            while X >= Y and len(stk) > 2:
                a, b = stk[-3], stk[-2]
                cycles.append(
                    dict(
                        rng=Y,
                        smax=max(a["smax"], b["smax"]),
                        smin=min(a["smin"], b["smin"]),
                        ids=(a["id"], b["id"]),
                    )
                )
                if len(stk) > 3:
                    # Algorithm 3: stk_{i-3} <- extrema of stk_{i-3}, stk_{i-2}, stk_{i-1}
                    c = stk[-4]
                    c["smax"] = max(c["smax"], a["smax"], b["smax"])
                    c["smin"] = min(c["smin"], a["smin"], b["smin"])
                else:
                    # Bibbo et al. 2022 p.5 note: stk_{i-3} does not exist when len(stk)==3.
                    # Here we merge into the remaining top entry is NOT done (paper silent).
                    pass
                del stk[-3:-1]
                if len(stk) > 2:
                    X = abs(stk[-1]["eps"] - stk[-2]["eps"])
                    Y = abs(stk[-2]["eps"] - stk[-3]["eps"])
                if log is not None:
                    log.append(("cycle", cycles[-1], [dict(e) for e in stk]))
    return cycles, stk


def fmt(stk):
    return "; ".join(
        f"stk{n}=(eps={e['eps']}, smax={e['smax']}, smin={e['smin']})" for n, e in enumerate(stk)
    )


if __name__ == "__main__":
    print("=== Fig. 2 (p.644): samples (eps [ue], sigma [MPa]) ===")
    fig2 = [(2000, 245), (3000, 378), (4500, 294), (1500, 134)]
    log = []
    cyc, stk = count(fig2, log)
    for ev in log:
        print(ev[0], ev[1] if ev[0] == "push" else ev[1], "->", fmt(ev[2]))
    print("paper: cycle stk0-stk1 (2000-4500), smax = 378 [p.644 step 5]")
    assert cyc[0]["rng"] == 2500 and cyc[0]["smax"] == 378, cyc
    print("=== Fig. 3 (p.644-645): ===")
    fig3 = [(2000, 203), (4500, 294), (3500, 356), (5000, 254), (1500, 192)]
    log = []
    cyc, stk = count(fig3, log)
    for ev in log:
        print(ev[0], ev[1], "->", fmt(ev[2]))
    print(
        "paper: small cycle 1-2-3 deps=1000 smax=356; large 0-3-4 deps=3000 smax=356;"
        " Eqs (13)-(14): stk1=(5000,254,254), stk0=(2000,356,203)"
    )
    assert cyc[0]["rng"] == 1000 and cyc[0]["smax"] == 356
    assert cyc[1]["rng"] == 3000 and cyc[1]["smax"] == 356
    print("cycles:", cyc)
    print("ALL LANGLAIS WORKED EXAMPLES REPRODUCED")
