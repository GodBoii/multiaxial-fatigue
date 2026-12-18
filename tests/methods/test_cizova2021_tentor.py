"""KHALIJ, WANG2018, MDC and SIH against the thesis of Cízová (2021) on 163 FatLim tension-torsion cases.

Source: E. Cízová, master thesis, CTU Prague (2021), Chapter 5 (Tables 5.1-5.2, pp. 55-57), appendix
files FatLim_TenTor_nova_kriteria.xlsx / Results_TenTor.mat and the MATLAB functions Khalij.m,
Wang.m, Margetin.m and MDC.m (read, not copied); data in tests/data/papers/cizova2021_tentor.csv with
its provenance (FatLim, doi:10.1111/ffe.12822, redistributed with the permission of J. Papuga).

These are cross-checks against another implementation of the same published criteria, not
reproductions of the original papers (those are tests/methods/test_khalij.py, test_wang2018.py and
test_mdc.py). The thesis Delta FI is LHS/RHS - 1 with the right-hand side of the fatigue-limit form:
D - 1 for Khalij, tau_eq / t_-1 - 1 for Wang and tau_r / t_-1 - 1 for Margetin.

Findings:
- KHALIJ (OP setting, the registered one), the 56 cases without mean stress: equal to 1e-9. The
  repository refuses cases with a mean stress (LoadingScopeError), where the thesis applies the
  mean-stress terms the repository does not implement (see the module docstring of KHALIJ).
- WANG2018: equal to the sampling of the thesis code (101 instants per cycle against 3600 here),
  at most 3.3e-3, on 150 cases. On 13 cases the source's rule leaves the critical plane undefined
  and the two codes choose differently; the repository's choice gives the larger tau_eq on each:
  - 11 cases with a symmetric weighting (alternating axial stress, constant or in-phase shear with
    sigma_m = 0): the sign of the weighted mean angle, Eqs. (5)-(6), is a sum that vanishes, so the
    thesis sign comes from rounding (it flips with the number of samples); the repository takes
    phi_hat >= 0, documented in its Repository choices (a sum within SIGN_RTOL counts as zero,
    so the choice does not depend on the platform: PR #141);
  - 2 cases with sigma_a = 2 tau_a at 90 deg: tau_max is constant, W of Eq. (7) is 0/0; the
    repository uses the fallback of the source's Section 3.2 (plane of the largest normal stress).
- MDC: the thesis picks, among the planes whose shear amplitude rounded to 1e-3 MPa equals the
  maximum, the one with the largest tau_r, on a pi/1000 grid. The repository's damage function on
  that grid with that rule gives the thesis values to 1e-6. With the repository's own plane search
  (maximum C_a, ties within a tight tolerance) the in-phase cases agree within 2.2e-3 and the
  90 deg out-of-phase cases differ by up to 0.49: on a nearly circular shear path C_a is almost the
  same on many planes while tau_r, through k(sigma_a), is not, so the "maximum shear amplitude"
  plane of the criterion is ill-conditioned. Reported, not a defect of either code.
- SIH (Zenner et al. 2000 Eq. 6) against the thesis Liu-Zenner, 42 cases without mean stress in
  SIH's scope: 1e-8 in phase, 2.1e-5 out of phase (Gauss-Legendre against MATLAB integral2).
"""

import numpy as np
import pandas as pd
import pytest
from _paper import load_table

from multifat.cli import run as runmod
from multifat.models.cp_methods.mdc import mdc_equivalent_shear
from multifat.models.errors import LoadingScopeError
from multifat.models.registry import get_models

TENTOR = load_table("cizova2021_tentor")
Z = np.zeros((3, 3))
R_LIST = runmod.build_R_list(n1=runmod.DCMESH_N1, n2=runmod.DCMESH_N2)


def harmonics(r):
    """Importer slots: axial sigma_yy, torsion tau_xy; channel c_a sin(wt - d) + c_m."""
    S_mean, S_sin, S_cos = np.zeros((3, 3)), np.zeros((3, 3)), np.zeros((3, 3))
    d = np.radians(r.d_txy)
    S_mean[1, 1] = r.sx_m
    S_mean[0, 1] = S_mean[1, 0] = r.txy_m
    S_sin[1, 1] = r.sx_a
    S_sin[0, 1] = S_sin[1, 0] = r.txy_a * np.cos(d)
    S_cos[0, 1] = S_cos[1, 0] = -r.txy_a * np.sin(d)
    return {"S_mean": S_mean, "S_sin": S_sin, "S_cos": S_cos, "E_sin": Z, "E_cos": Z, "E_mean": Z}


def params(r):
    """The thesis takes the bending limits when no tension limit is given."""
    f_m1, f_0 = (r.f_m1, r.f_0) if r.f_m1 else (r.b_m1, r.b_0)
    return {
        "Sigm1": f_m1,
        "Taum1": r.t_m1,
        "Sig0": f_0 or None,
        "Tau0": r.t_0 or None,
        "sigma_f": r.sigma_f,
        "b_fat": r.b_sigma,
        "tau_f": r.tau_f,
        "b0": r.b_tau,
    }


def evaluate(model, r):
    h = harmonics(r)
    S0, S1 = h["S_mean"] + h["S_sin"], h["S_mean"] - h["S_sin"]
    result = model.evaluate_case(
        S0=S0, E0=Z, S1=S1, E1=Z, params=params(r), R_list=R_LIST, harmonics=h
    )
    return result.values[""]


ZERO_MEAN = (TENTOR["sx_m"] == 0) & (TENTOR["txy_m"] == 0)
# Wang's critical plane is undefined (see the module docstring)
SYMMETRIC = (TENTOR["sx_m"] == 0) & (
    ((TENTOR["txy_a"] == 0) & (TENTOR["txy_m"] != 0)) | (TENTOR["curve"] == "SiB016")
)
CONSTANT_TAU_MAX = (TENTOR["d_txy"] == 90) & np.isclose(TENTOR["sx_a"], 2 * TENTOR["txy_a"])


def test_khalij_op_zero_mean():
    (model,) = get_models(["KHALIJ"])
    rows = TENTOR[ZERO_MEAN]
    got = np.array([evaluate(model, r) - 1.0 for r in rows.itertuples()])
    assert len(rows) == 56
    np.testing.assert_allclose(got, rows["dFI_KHALIJ_OP"], atol=1e-9)


def test_khalij_refuses_mean_stress():
    (model,) = get_models(["KHALIJ"])
    r = next(TENTOR[~ZERO_MEAN].itertuples())
    with pytest.raises(LoadingScopeError):
        evaluate(model, r)


@pytest.fixture(scope="module")
def wang():
    (model,) = get_models(["WANG2018"])
    got = np.array([evaluate(model, r) / r.t_m1 - 1.0 for r in TENTOR.itertuples()])
    return pd.Series(got, index=TENTOR.index)


def test_wang_within_the_sampling_of_the_thesis(wang):
    defined = ~(SYMMETRIC | CONSTANT_TAU_MAX)
    gap = (wang - TENTOR["dFI_WANG"])[defined].abs()
    assert int(defined.sum()) == 150
    assert gap.max() == pytest.approx(3.24e-3, abs=5e-5)  # 101 against 3600 instants


def test_wang_undefined_plane_cases_take_the_larger_tau_eq(wang):
    undefined = SYMMETRIC | CONSTANT_TAU_MAX
    assert int(undefined.sum()) == 13
    assert (wang[undefined] >= TENTOR.loc[undefined, "dFI_WANG"] - 1e-6).all()


def _thesis_margetin(r, step=np.pi / 1000):
    """Margetin.m plane rule on its grid, with the repository's damage function (zero means)."""
    theta = np.arange(0.0, np.pi / 2 + 1e-12, step)  # the half sphere holds every plane
    phi = np.arange(-np.pi / 2, np.pi / 2 + 1e-12, step)
    TH, PH = np.meshgrid(theta, phi, indexing="ij")
    d = np.radians(r.d_txy)
    s2 = np.sin(TH) ** 2
    n_sin = r.sx_a * s2 * np.cos(PH) ** 2 + r.txy_a * s2 * np.cos(d) * np.sin(2 * PH)
    n_cos = -r.txy_a * s2 * np.sin(d) * np.sin(2 * PH)
    N_a = np.hypot(n_sin, n_cos)
    f = (-0.5 * r.sx_a * np.sin(2 * PH) + r.txy_a * np.cos(d) * np.cos(2 * PH)) * np.sin(TH)
    g = (-r.txy_a * np.sin(d) * np.cos(2 * PH)) * np.sin(TH)
    p = -0.5 * (r.sx_a * np.cos(PH) ** 2 + r.txy_a * np.cos(d) * np.sin(2 * PH)) * np.sin(2 * TH)
    q = 0.5 * (r.txy_a * np.sin(d) * np.sin(2 * PH)) * np.sin(2 * TH)
    h = 0.5 * (f * f + g * g + p * p + q * q)
    C_a = np.sqrt(h + np.sqrt(np.maximum(h * h - (f * q - g * p) ** 2, 0.0)))
    tied = np.round(C_a, 3) == np.round(C_a, 3).max()
    tau_r = mdc_equivalent_shear(N_a[tied], C_a[tied], r.sigma_f, r.b_sigma, r.tau_f, r.b_tau)
    return tau_r.max() / r.t_m1 - 1.0


@pytest.mark.parametrize("curve", ["AR1001", "AR1004", "FAD010", "FAD096", "GrN002", "PSSB003"])
def test_mdc_damage_with_the_thesis_plane_rule(curve):
    r = next(TENTOR[TENTOR["curve"] == curve].itertuples())
    assert r.sx_m == 0 and r.txy_m == 0
    assert _thesis_margetin(r) == pytest.approx(r.dFI_MARGETIN, abs=1e-6)


def test_mdc_own_plane_search_ill_conditioned_out_of_phase():
    (model,) = get_models(["MDC"])
    rows = TENTOR[ZERO_MEAN]
    got = np.array([evaluate(model, r) / r.t_m1 - 1.0 for r in rows.itertuples()])
    gap = np.abs(got - rows["dFI_MARGETIN"].to_numpy())
    in_phase = rows["d_txy"].to_numpy() == 0
    assert gap[in_phase].max() == pytest.approx(2.157e-3, abs=1e-5)  # rounding band of C_a
    assert gap[~in_phase].max() == pytest.approx(0.4927, abs=1e-3)


def test_sih_against_the_thesis_liu_zenner_zero_mean():
    """Zenner et al. (2000) Eq. (6) without means: the thesis LZ (MCC shear amplitude, integral2)
    against SIH (longest chord = MCC, Gauss-Legendre quadrature); tau_W/sigma_W outside
    [0.577, 0.866] is out of SIH's scope."""
    from multifat.models.errors import MaterialScopeError

    (model,) = get_models(["SIH"])
    got, ref, out_of_phase = [], [], []
    for r in TENTOR[ZERO_MEAN].itertuples():
        try:
            got.append(evaluate(model, r) - 1.0)
        except MaterialScopeError:
            continue
        ref.append(r.dFI_LZ)
        out_of_phase.append(r.d_txy != 0)
    got, ref, out_of_phase = map(np.asarray, (got, ref, out_of_phase))
    assert got.size == 42
    np.testing.assert_allclose(got[~out_of_phase], ref[~out_of_phase], atol=1e-8)
    np.testing.assert_allclose(got[out_of_phase], ref[out_of_phase], atol=5e-5)  # quadrature
