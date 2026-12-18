"""Master-curve (S-N) models of issue #38: Kohout & Vechet, Stromeyer, Palmgren, Bastenaire."""

from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd
import pytest
import scipy.special as sp

from multifat.eval.fitting import fit_power_law_with_survival_std
from multifat.eval.sn_curves import curve_dp, curve_life, fit_sn_curve

N = np.logspace(4.0, 7.5, 25)


def _kv(Nf, sigma_inf=300.0, C=2.0e6, b=-0.12):
    """Kohout & Vechet (2001) Eq. (H2): sigma = sigma_inf (N / (N + C))^b."""
    return sigma_inf * (Nf / (Nf + C)) ** b


def _palmgren(Nf, a=700.0, b=-0.15, B=1000.0, dp_inf=220.0):
    """Palmgren (1924, 1945): DP = a (N + B)^b + DP_inf."""
    return a * (Nf + B) ** b + dp_inf


def _bastenaire(Nf, A=5e7, alpha=0.005, dp_inf=200.0):
    """Bastenaire (1960, 1971): DP = DP_inf + (1/alpha) W_0(alpha A / N)."""
    Nf = np.asarray(Nf, dtype=float)
    y = (alpha * A) / Nf
    x = np.empty_like(y, dtype=float)
    m = y > 1e-12
    if alpha > 0:
        x[m] = sp.lambertw(y[m]).real / alpha
    x[~m] = A / Nf[~m]
    return dp_inf + x


def test_basquin_is_the_established_fit_bit_for_bit():
    DP = 500.0 * N**-0.1 * np.exp(np.random.default_rng(0).normal(0, 0.05, N.size))
    fit = fit_sn_curve(N, DP, stdnum=1.3)
    reference = fit_power_law_with_survival_std(N, DP, stdnum=1.3)
    assert {k: fit[k] for k in reference} == reference
    assert fit["sn_model"] == "basquin" and fit["valid"]


def test_kohout_vechet_recovers_its_parameters_and_geometry():
    fit = fit_sn_curve(N, _kv(N), model="kohout_vechet")
    assert fit["valid"], fit["reason"]
    p = fit["params"]
    assert p["DP_inf"] == pytest.approx(300.0, rel=1e-6)
    assert p["sigma_inf"] == pytest.approx(300.0, rel=1e-6)
    assert p["C"] == pytest.approx(2.0e6, rel=1e-5)
    assert p["b"] == pytest.approx(-0.12, rel=1e-6)
    assert fit["param_se"]["ln_DP_inf"] == fit["param_se"]["ln_sigma_inf"]
    # Eq. (10): DP_inf = a C^b, so the Basquin asymptote is a N^b for N << C
    assert fit["A"] == pytest.approx(300.0 * 2.0e6**0.12, rel=1e-5)
    small = np.array([10.0, 100.0])
    assert curve_dp(fit, small) == pytest.approx(fit["A"] * small**-0.12, rel=1e-4)
    # Log-log slope b/2 at N = C (paper, Section 5)
    h = 1e-4
    slope = (math.log(_kv(2.0e6 * math.exp(h))) - math.log(_kv(2.0e6 * math.exp(-h)))) / (2 * h)
    assert slope == pytest.approx(-0.06, rel=1e-6)


def test_palmgren_recovers_its_parameters_and_geometry():
    N_wide = np.logspace(3.0, 7.5, 30)
    fit = fit_sn_curve(N_wide, _palmgren(N_wide), model="palmgren")
    assert fit["valid"], fit["reason"]
    p = fit["params"]
    assert p["DP_inf"] == pytest.approx(220.0, rel=1e-5)
    assert p["sigma_inf"] == pytest.approx(220.0, rel=1e-5)
    assert p["a"] == pytest.approx(700.0, rel=1e-4)
    assert p["b"] == pytest.approx(-0.15, rel=1e-4)
    assert p["B"] == pytest.approx(1000.0, rel=1e-3)
    assert fit["param_se"]["ln_DP_inf"] == fit["param_se"]["ln_sigma_inf"]
    # Low-cycle limit approaches static strength at N = 0: a B^b + DP_inf
    static_est = curve_dp(fit, 1e-6)
    assert static_est == pytest.approx(700.0 * 1000.0**-0.15 + 220.0, rel=1e-3)
    # High-cycle asymptote approaches DP_inf
    assert curve_dp(fit, 1e12) == pytest.approx(_palmgren(1e12), rel=1e-3)
    assert curve_dp(fit, 1e25) == pytest.approx(220.0, rel=1e-2)


def test_bastenaire_recovers_its_parameters_and_geometry():
    fit = fit_sn_curve(N, _bastenaire(N), model="bastenaire")
    assert fit["valid"], fit["reason"]
    p = fit["params"]
    assert p["DP_inf"] == pytest.approx(200.0, rel=1e-5)
    assert p["sigma_inf"] == pytest.approx(200.0, rel=1e-5)
    assert p["A"] == pytest.approx(5e7, rel=1e-4)
    assert p["alpha"] == pytest.approx(0.005, rel=1e-4)
    assert fit["param_se"]["ln_DP_inf"] == fit["param_se"]["ln_sigma_inf"]
    # High-cycle asymptote approaches DP_inf
    assert curve_dp(fit, 1e12) == pytest.approx(200.0, rel=1e-3)


@pytest.mark.parametrize("model", ["kohout_vechet", "stromeyer", "palmgren", "bastenaire"])
def test_inverse_round_trip_and_infinite_life_below_the_limit(model):
    rng = np.random.default_rng(1)
    if model == "palmgren":
        n_eval = np.logspace(2.0, 7.5, 25)
        DP = _palmgren(n_eval) * np.exp(rng.normal(0.0, 0.01, n_eval.size))
        fit = fit_sn_curve(n_eval, DP, model=model)
    elif model == "bastenaire":
        DP = _bastenaire(N) * np.exp(rng.normal(0.0, 0.01, N.size))
        fit = fit_sn_curve(N, DP, model=model)
    else:
        DP = _kv(N) * np.exp(rng.normal(0.0, 0.02, N.size))
        fit = fit_sn_curve(N, DP, model=model)
    assert fit["valid"], fit["reason"]
    lives = np.array([3e4, 2e5, 5e6])
    assert curve_life(fit, curve_dp(fit, lives)) == pytest.approx(lives, rel=1e-6)
    limit = fit["params"]["sigma_inf"] * fit["shift"]
    assert np.all(np.isinf(curve_life(fit, np.array([0.5 * limit, limit]))))


def test_survival_shift_is_a_vertical_shift_in_ln_dp():
    DP = _kv(N) * np.exp(np.random.default_rng(2).normal(0.0, 0.03, N.size))
    median = fit_sn_curve(N, DP, model="kohout_vechet")
    shifted = fit_sn_curve(N, DP, stdnum=1.2815516, model="kohout_vechet")
    ratio = curve_dp(shifted, N) / curve_dp(median, N)
    assert ratio == pytest.approx(np.exp(-1.2815516 * median["STD_ln_DP"]), rel=1e-9)


def test_unidentifiable_fits_are_rejected_with_a_reason():
    straight = 500.0 * N**-0.1  # no knee: C runs to its bound
    fit = fit_sn_curve(N, straight, model="kohout_vechet")
    assert not fit["valid"] and "not identifiable" in fit["reason"]
    few_kv = fit_sn_curve(N[:4], _kv(N[:4]), model="kohout_vechet")
    assert not few_kv["valid"] and "at least 6" in few_kv["reason"]
    few_palmgren = fit_sn_curve(N[:6], _palmgren(N[:6]), model="palmgren")
    assert not few_palmgren["valid"] and "at least 8" in few_palmgren["reason"]
    few_bastenaire = fit_sn_curve(N[:4], _bastenaire(N[:4]), model="bastenaire")
    assert not few_bastenaire["valid"] and "at least 6" in few_bastenaire["reason"]
    with pytest.raises(ValueError, match="unknown S-N model"):
        fit_sn_curve(N, _kv(N), model="unknown_model")


def test_pipeline_records_the_model_and_compare_refuses_mixtures(tmp_path):
    from multifat.cli.compare import collect_all_results
    from multifat.cli.pipeline import run_workbook
    from workbook_factory import write_workbook

    wb = write_workbook(tmp_path / "Sn.xlsx")
    run_workbook(wb, models=["CROSSLAND"], results_dir=tmp_path / "r" / "a")
    outcomes = run_workbook(
        wb, models=["CROSSLAND"], results_dir=tmp_path / "r" / "b", sn_model="stromeyer"
    )
    side = json.loads((tmp_path / "r" / "b" / "Sn_calibration.json").read_text(encoding="utf-8"))
    assert side["provenance"]["settings"]["master_curve_model"] == "stromeyer"
    if outcomes[0].status == "ok":
        df = pd.read_csv(tmp_path / "r" / "b" / "CROSSLAND_Sn.csv")
        assert (df.SN_model == "stromeyer").all()
    else:  # an unidentifiable fit is skipped with its reason, never replaced by Basquin
        assert "S-N model not usable" in outcomes[0].reason
    base = pd.read_csv(tmp_path / "r" / "a" / "CROSSLAND_Sn.csv")
    assert (base.SN_model == "basquin").all()
    outcomes_bast = run_workbook(
        wb, models=["CROSSLAND"], results_dir=tmp_path / "r" / "c", sn_model="bastenaire"
    )
    side_bast = json.loads(
        (tmp_path / "r" / "c" / "Sn_calibration.json").read_text(encoding="utf-8")
    )
    assert side_bast["provenance"]["settings"]["master_curve_model"] == "bastenaire"
    if outcomes_bast[0].status == "ok":
        df_bast = pd.read_csv(tmp_path / "r" / "c" / "CROSSLAND_Sn.csv")
        assert (df_bast.SN_model == "bastenaire").all()
    if outcomes[0].status == "ok":
        with pytest.raises(ValueError, match="mixes master-curve models"):
            collect_all_results(tmp_path / "r")


def test_censored_fit_with_runouts_prevents_infinite_lives_on_failures():
    from pathlib import Path
    from multifat.imp.experimental_data import extract_uniaxial_tension, load_material_workbook

    data = load_material_workbook(Path("Experimental_Data") / "8_AISI316L.xlsx")
    uniax = extract_uniaxial_tension(data)["AISI316L"]
    assert len(uniax["points"]) == 6  # d128: the author-corrected tests only
    assert len(uniax["runouts"]) == 3

    N_f = np.array([p["Nf_cycles"] for p in uniax["points"]])
    DP_f = np.array([p["sigma_a_MPa"] for p in uniax["points"]])
    N_r = np.array([p["Nf_cycles"] for p in uniax["runouts"]])
    DP_r = np.array([p["sigma_a_MPa"] for p in uniax["runouts"]])

    # 271.6-289 MPa: no S-N model is determined by these failures (identifiability gate, #74)
    for model in ("kohout_vechet", "stromeyer", "bastenaire"):
        fit = fit_sn_curve(N_f, DP_f, model=model, N_runout=N_r, DP_runout=DP_r)
        assert not fit["valid"] and "not identifiable" in fit["reason"]

    # on a curve with a knee and run-outs the censored fits give finite lives above DP_inf
    rng = np.random.default_rng(7)
    N_k = np.logspace(4.0, 6.3, 14)
    DP_k = (400.0 * N_k**-0.12 + 180.0) * np.exp(rng.normal(0, 0.005, N_k.size))
    N_kr, DP_kr = np.full(3, 1e7), np.array([182.0, 185.0, 188.0])
    for model in ("kohout_vechet", "stromeyer", "bastenaire"):
        fit = fit_sn_curve(N_k, DP_k, model=model, N_runout=N_kr, DP_runout=DP_kr)
        assert fit["valid"], fit["reason"]
        assert fit["n_runout"] == 3
        dp_inf = fit["params"]["DP_inf"]
        assert dp_inf < float(np.min(DP_k))
        assert fit["params"]["sigma_inf"] == dp_inf
        pred_lives = curve_life(fit, DP_k)
        assert np.all(np.isfinite(pred_lives)) and np.all(pred_lives > 0)
        assert np.isinf(curve_life(fit, dp_inf))
        assert np.isinf(curve_life(fit, 0.9 * dp_inf))

    # Palmgren (4 parameters) is rejected on the six AISI 316L failures as well
    fit_palmgren = fit_sn_curve(N_f, DP_f, model="palmgren", N_runout=N_r, DP_runout=DP_r)
    assert not fit_palmgren["valid"]

    # On LCF-HCF data with run-outs, Palmgren is identifiable and prevents infinite lives
    rng = np.random.default_rng(42)
    N_synth_f = np.logspace(2.5, 6.2, 20)
    DP_synth_f = (700.0 * (N_synth_f + 1000.0) ** -0.15 + 220.0) * np.exp(
        rng.normal(0, 0.01, N_synth_f.size)
    )
    N_synth_r = np.array([1e7, 1e7, 1e7])
    DP_synth_r = np.array([215.0, 218.0, 221.0])
    fit_palmgren_synth = fit_sn_curve(
        N_synth_f, DP_synth_f, model="palmgren", N_runout=N_synth_r, DP_runout=DP_synth_r
    )
    assert fit_palmgren_synth["valid"], fit_palmgren_synth["reason"]
    assert fit_palmgren_synth["params"]["DP_inf"] < float(np.min(DP_synth_f))
    synth_pred = curve_life(fit_palmgren_synth, DP_synth_f)
    assert np.all(np.isfinite(synth_pred))


def test_censored_fit_recovers_synthetic_parameters():
    rng = np.random.default_rng(42)
    DP_inf_true = 250.0
    C_true = 1.0e6
    b_true = -0.15

    N_fail = np.logspace(4.0, 6.2, 18)
    DP_fail = (
        DP_inf_true
        * (N_fail / (N_fail + C_true)) ** b_true
        * np.exp(rng.normal(0, 0.02, N_fail.size))
    )

    # Run-outs at 1e7 cycles at load levels near the endurance limit
    N_run = np.array([1.0e7, 1.0e7, 1.0e7])
    DP_run = np.array([245.0, 248.0, 252.0])

    fit = fit_sn_curve(N_fail, DP_fail, model="kohout_vechet", N_runout=N_run, DP_runout=DP_run)
    assert fit["valid"], fit["reason"]
    assert fit["n_runout"] == 3
    p = fit["params"]
    assert p["DP_inf"] == pytest.approx(DP_inf_true, rel=0.08)
    assert p["b"] == pytest.approx(b_true, rel=0.15)
    assert np.all(np.isfinite(list(fit["param_se"].values())))
