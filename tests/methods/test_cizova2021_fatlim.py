"""FatLim results of Cízová (2021) and Papuga, Cízová & Karolczuk (2021) for Crossland and Sines.

Sources: E. Cízová, master thesis, CTU Prague (2021), Tables 6.1-6.3 (pp. 84-94) and Section 6.1; the
appendix files of the thesis (tests/data/papers/cizova2021_fatlim.csv and cizova2021_dummy.csv, with
their provenance); J. Papuga, E. Cízová, A. Karolczuk, Materials 14 (2021) 206,
doi:10.3390/ma14010206, Tables 2-3 (pp. 18-19). The FatLim load cases are redistributed with the
permission of J. Papuga.

These are cross-checks against another implementation (the thesis MATLAB code), not reproductions of
the original Crossland (1956) or Sines (1955) papers: they test the repository's sqrt(J2,a) (MCC and
MCE), hydrostatic amplitude and mean on 286 + 453 four-channel harmonic load cases.
- Crossland: the thesis form sigma_eq = kappa sqrt(J2,a) + (3 - sqrt(3) kappa) sigma_H,max, kappa =
  f_-1/t_-1, is the repository's index times f_-1 (Papadopoulos et al. 1997, Eqs. 65-66), so
  Delta FI = crossland_index - 1.
- Sines: the thesis calibrates with f_0 (sigma_eq = kappa sqrt(J2,a) + (6 f_-1/f_0 - sqrt(3) kappa)
  max(0, sigma_H,m), f_0 = sqrt(2) f_-1 when not given), while the repository's SINES uses the
  printed Eq. (64) with Su; ``sines_index`` is therefore called with the thesis coefficient and the
  thesis clipping of a negative mean, to check the shared invariants.

Findings:
- MCE, every row: the repository equals the thesis to 1e-9.
- MCC, the 453 synthetic sensitivity cases: equal to 5e-10, so the two codes use the same formula
  (article Eq. 56). On FatLim the stored MCC column differs from that formula on 28 of 286 rows by up
  to 3.3e-4 in Delta FI (row 106); a path sampled at 101 points reduces but does not remove the gap,
  so the column comes from another run. Strict xfail, with the size of the gap checked separately.
- The statistics of the article Tables 2-3 and thesis Tables 6.1-6.3 use the population standard
  deviation. Thesis Table 6.2 prints 17.7 % as the maximum Crossland MCC Delta FI of the
  out-of-phase cases; the data and the article Table 2 give 17.9 %: strict xfail (misprint).
"""

import numpy as np
import pandas as pd
import pytest
from _paper import load_table

from multifat.models.invariant_methods.crossland import crossland_index
from multifat.models.invariant_methods.sines import sines_index
from multifat.models.invariant_methods.stress_invariants import hydrostatic_amplitude_mean

FATLIM = load_table("cizova2021_fatlim")
DUMMY = load_table("cizova2021_dummy")


def tube_parts(r):
    """S_mean, S_sin, S_cos in the tube frame (x axial, y hoop, z radial), c_a sin(wt - d) + c_m."""
    amp = {"x": r.sx_a, "y": getattr(r, "sy_a", 0.0), "z": getattr(r, "sz_a", 0.0), "t": r.txy_a}
    mean = {
        "x": getattr(r, "sx_m", 0.0),
        "y": getattr(r, "sy_m", 0.0),
        "z": getattr(r, "sz_m", 0.0),
        "t": getattr(r, "txy_m", 0.0),
    }
    phase = {
        "x": getattr(r, "d_sx", 0.0),
        "y": getattr(r, "d_sy", 0.0),
        "z": getattr(r, "d_sz", 0.0),
        "t": r.d_txy,
    }

    def tensor(v):
        return np.array([[v["x"], v["t"], 0.0], [v["t"], v["y"], 0.0], [0.0, 0.0, v["z"]]])

    d = {k: np.radians(v) for k, v in phase.items()}
    sin = tensor({k: amp[k] * np.cos(d[k]) for k in amp})
    cos = tensor({k: -amp[k] * np.sin(d[k]) for k in amp})
    return tensor(mean), sin, cos


def thesis_sines(r, rule):
    """Sines with the thesis calibration (f_0, clipped mean) through the repository invariants."""
    M, S_sin, S_cos = tube_parts(r)
    f_0 = getattr(r, "f_0", 0.0) or np.sqrt(2.0) * r.f_m1
    kappa = 6.0 * r.t_m1 / f_0 - np.sqrt(3.0)
    if hydrostatic_amplitude_mean(M, S_sin, S_cos)[1] < 0.0:
        kappa = 0.0  # the thesis takes max(0, sigma_H,m)
    return sines_index(M, S_sin, S_cos, r.t_m1, kappa, rule)


def repo_delta_fi(rule):
    """Delta FI of Crossland and Sines for the 286 FatLim rows."""
    cro, sin = [], []
    for r in FATLIM.itertuples():
        M, S_sin, S_cos = tube_parts(r)
        cro.append(crossland_index(M, S_sin, S_cos, r.f_m1, r.t_m1, rule) - 1.0)
        sin.append(thesis_sines(r, rule) - 1.0)
    return np.array(cro), np.array(sin)


REPO = {rule: repo_delta_fi(rule) for rule in ("mcc", "mce")}


def test_mce_every_fatlim_row():
    cro, sin = REPO["mce"]
    np.testing.assert_allclose(cro, FATLIM["dFI_CRO_MCE"], atol=1e-8)
    np.testing.assert_allclose(sin, FATLIM["dFI_SIN_MCE"], atol=1e-8)


@pytest.mark.xfail(strict=True, reason="FatLim MCC column of the thesis from another run (28 rows)")
def test_mcc_every_fatlim_row():
    cro, _ = REPO["mcc"]
    np.testing.assert_allclose(cro, FATLIM["dFI_CRO_MCC"], atol=1e-8)


def test_size_of_the_fatlim_mcc_gap():
    """The gap of the stored MCC column is small and the same for both criteria (same sqrt(J2,a))."""
    cro, sin = REPO["mcc"]
    gap_cro = cro - FATLIM["dFI_CRO_MCC"].to_numpy()
    gap_sin = sin - FATLIM["dFI_SIN_MCC"].to_numpy()
    assert np.abs(gap_cro).max() == pytest.approx(3.32e-4, abs=1e-6)
    assert int(np.sum(np.abs(gap_cro) > 1e-8)) == 28
    assert np.abs(gap_sin).max() == pytest.approx(np.abs(gap_cro).max(), rel=1e-6)


@pytest.mark.parametrize("rule", ["mcc", "mce"])
def test_sensitivity_cases_both_rules(rule):
    """Section 6.1: FI = sigma_eq/f_-1 and FI/FI(delta = 0) of the 453 synthetic cases."""
    R = rule.upper()
    cro = np.array(
        [crossland_index(*tube_parts(r), r.f_m1, r.t_m1, rule) for r in DUMMY.itertuples()]
    )
    sin = np.array([thesis_sines(r, rule) for r in DUMMY.itertuples()])
    np.testing.assert_allclose(cro, DUMMY[f"FI_CRO_{R}"], atol=1e-8)
    np.testing.assert_allclose(sin, DUMMY[f"FI_SIN_{R}"], atol=1e-8)
    # FI / FI(delta = 0) of the same material and amplitude pair
    keys = DUMMY[["sx_a", "txy_a", "t_m1"]].apply(tuple, axis=1)
    for values, column in ((cro, f"ratio_CRO_{R}"), (sin, f"ratio_SIN_{R}")):
        ref = pd.Series(values).groupby(keys.where(DUMMY["d_txy"] == 0)).first()
        np.testing.assert_allclose(values / keys.map(ref).to_numpy(), DUMMY[column], atol=1e-8)
    if rule == "mce":  # article Fig. 8 and Eq. (81): no phase effect for Crossland with MCE
        np.testing.assert_allclose(DUMMY["ratio_CRO_MCE"], 1.0, atol=1e-8)


# mean, population SD, max, min of 100 Delta FI (%), as printed
PRINTED = [
    # source, subset, criterion, rule, mean, sd, max, min
    ("thesis Tab. 6.1", "all", "CRO", "mcc", -7.7, 14.4, 26.5, -61.8),
    ("thesis Tab. 6.1", "all", "CRO", "mce", -4.0, 14.3, 29.8, -61.8),
    ("thesis Tab. 6.1", "all", "SIN", "mcc", -2.8, 20.5, 140.4, -48.8),
    ("thesis Tab. 6.1", "all", "SIN", "mce", 1.0, 19.8, 140.4, -40.2),
    ("thesis Tab. 6.2", "oop", "CRO", "mcc", -12.3, 13.2, 17.7, -47.4),
    ("thesis Tab. 6.2", "oop", "CRO", "mce", 2.2, 12.1, 29.8, -33.0),
    ("thesis Tab. 6.2", "oop", "SIN", "mcc", -8.7, 19.6, 33.6, -48.8),
    ("thesis Tab. 6.2", "oop", "SIN", "mce", 5.7, 17.2, 38.8, -32.2),
    ("thesis Tab. 6.3", "oop_no_mean", "CRO", "mcc", -14.3, 8.6, 3.2, -30.9),
    ("thesis Tab. 6.3", "oop_no_mean", "CRO", "mce", 5.4, 9.3, 27.2, -10.8),
    ("thesis Tab. 6.3", "oop_no_mean", "SIN", "mcc", -20.9, 13.9, 3.8, -48.8),
    ("thesis Tab. 6.3", "oop_no_mean", "SIN", "mce", -1.2, 15.2, 23.9, -32.2),
    ("article Tab. 2", "oop", "CRO", "mcc", -12.3, 13.2, 17.9, -47.4),
    ("article Tab. 2", "oop", "CRO", "mce", 2.2, 12.1, 29.8, -33.0),
    ("article Tab. 3", "oop_no_mean", "CRO", "mcc", -14.3, 8.6, 3.2, -30.9),
    ("article Tab. 3", "oop_no_mean", "CRO", "mce", 5.4, 9.3, 27.2, -10.8),
]


def _rows():
    for row in PRINTED:
        marks = []
        if row[:4] == ("thesis Tab. 6.2", "oop", "CRO", "mcc"):
            reason = "Table 6.2 prints max 17.7 %; data and article Table 2 give 17.9 %"
            marks = [pytest.mark.xfail(strict=True, reason=reason)]
        yield pytest.param(*row, id=f"{row[0]}-{row[2]}-{row[3]}", marks=marks)


@pytest.mark.parametrize("source, subset, criterion, rule, mean, sd, vmax, vmin", list(_rows()))
def test_printed_statistics(source, subset, criterion, rule, mean, sd, vmax, vmin):
    """The repository values give the printed statistics (MCC from the stored column's run aside)."""
    cro, sin = REPO[rule]
    values = pd.Series(100.0 * (cro if criterion == "CRO" else sin))
    sel = slice(None) if subset == "all" else FATLIM[subset].to_numpy() == 1
    v = values[sel]
    got = (v.mean(), v.std(ddof=0), v.max(), v.min())
    for g, printed in zip(got, (mean, sd, vmax, vmin)):
        assert abs(g - printed) <= 0.05 + 1e-6, (got, (mean, sd, vmax, vmin))
