"""Material sensitivity to non-proportional loading (eval/np_sensitivity.py) on synthetic data.

The finite-life tests build two exact Basquin series whose ratio is known; the fatigue-limit tests
check the pairing rules (lambda tolerance, mean state, reference life) and the spread guard.
"""

import numpy as np
import pytest

from multifat.eval.np_sensitivity import LAM_TOL, axial_torsion_path, np_sensitivity


def harmonics(sigma_a, tau_a, delta_deg, sigma_m=0.0, tau_m=0.0, radial=0.0):
    """Importer slots: axial sigma_yy = sigma_a sin wt, torsion tau_xy = tau_a sin(wt - delta)."""
    d = np.radians(delta_deg)
    S_sin, S_cos, S_mean = np.zeros((3, 3)), np.zeros((3, 3)), np.zeros((3, 3))
    S_sin[1, 1] = sigma_a
    S_sin[0, 1] = S_sin[1, 0] = tau_a * np.cos(d)
    S_cos[0, 1] = S_cos[1, 0] = -tau_a * np.sin(d)
    S_sin[0, 0] = radial
    S_mean[1, 1] = sigma_m
    S_mean[0, 1] = S_mean[1, 0] = tau_m
    return {"S_mean": S_mean, "S_sin": S_sin, "S_cos": S_cos}


def entry(observation, life, **kw):
    return {
        "meta": {"observation_type": observation, "Nf_cycles": life},
        "harmonics": harmonics(**kw),
    }


def basquin_series(A, b, lam, delta, lives, prefix):
    """Failures exactly on sigma_vM,a = A N^b at amplitude ratio lam."""
    out = {}
    for i, N in enumerate(lives):
        svm = A * N**b
        sigma_a = svm / np.sqrt(1.0 + 3.0 * lam**2)
        out[f"{prefix}{i}"] = entry(
            "failure", N, sigma_a=sigma_a, tau_a=lam * sigma_a, delta_deg=delta
        )
    return out


def test_path_description_and_phase_folding():
    p = axial_torsion_path(harmonics(200.0, 100.0, 90.0, sigma_m=50.0, tau_m=-20.0))
    assert (p.sigma_a, p.tau_a, p.sigma_m, p.tau_m) == pytest.approx((200, 100, 50, -20))
    assert p.delta == pytest.approx(90.0) and p.lam == pytest.approx(0.5)
    assert p.sigma_vM_a == pytest.approx(np.sqrt(200**2 + 3 * 100**2))
    assert axial_torsion_path(harmonics(200.0, 100.0, 135.0)).delta == pytest.approx(45.0)
    assert axial_torsion_path(harmonics(200.0, 100.0, 180.0)).delta == pytest.approx(0.0)


@pytest.mark.parametrize(
    "kw",
    [
        dict(sigma_a=200.0, tau_a=0.0, delta_deg=0.0),
        dict(sigma_a=0.0, tau_a=100.0, delta_deg=0.0),
        dict(sigma_a=200.0, tau_a=100.0, delta_deg=0.0, radial=50.0),
    ],
)
def test_out_of_scope_paths_are_not_described(kw):
    assert axial_torsion_path(harmonics(**kw)) is None


def test_finite_life_ratio_of_exact_basquin_series():
    lives = np.geomspace(1e4, 1e7, 8)
    cases = basquin_series(900.0, -0.08, 0.577, 0, lives, "ip")
    cases |= basquin_series(810.0, -0.08, 0.577, 90, lives, "op")
    (row,) = np_sensitivity({"cases": cases, "runouts": {}}, n_boot=200)
    assert row["status"] == "ok" and row["kind"] == "finite_life" and row["delta"] == 90
    assert row["eta_NP"] == pytest.approx(0.9, rel=1e-9)
    assert row["eta_low"] == pytest.approx(0.9, rel=1e-9)  # no scatter, no interval width
    assert row["eta_high"] == pytest.approx(0.9, rel=1e-9)


def test_different_slopes_give_the_ratio_at_N_ref():
    lives = np.geomspace(1e4, 1e7, 8)
    cases = basquin_series(900.0, -0.08, 0.5, 0, lives, "ip")
    cases |= basquin_series(1200.0, -0.10, 0.5, 90, lives, "op")
    (row,) = np_sensitivity({"cases": cases}, N_ref=1e5, n_boot=50)
    assert row["eta_NP"] == pytest.approx(1200 * 1e5**-0.10 / (900 * 1e5**-0.08), rel=1e-9)


def test_finite_life_skips_without_extrapolation_or_identifiability():
    short = np.geomspace(1e4, 3e5, 8)
    cases = basquin_series(900.0, -0.08, 0.5, 0, short, "ip")
    cases |= basquin_series(810.0, -0.08, 0.5, 90, short, "op")
    (row,) = np_sensitivity({"cases": cases}, n_boot=10)
    assert row["status"] == "skipped" and "N_ref outside" in row["reason"]
    few = basquin_series(900.0, -0.08, 0.5, 0, np.geomspace(1e4, 1e7, 3), "ip")
    few |= basquin_series(810.0, -0.08, 0.5, 90, np.geomspace(1e4, 1e7, 8), "op")
    (row,) = np_sensitivity({"cases": few}, n_boot=10)
    assert row["status"] == "skipped" and "3 < 5" in row["reason"]


def test_limits_pairing_rules_and_spread_guard():
    lim = "fatigue limit"
    runouts = {
        "ip": entry(lim, 1e6, sigma_a=400.0, tau_a=231.0, delta_deg=0),
        "op_close_lambda": entry(
            lim, 1e6, sigma_a=420.0, tau_a=231.0 * 420 / 400 * 1.02, delta_deg=90
        ),
        "op_far_lambda": entry(lim, 1e6, sigma_a=420.0, tau_a=420.0, delta_deg=90),
        "op_other_mean": entry(lim, 1e6, sigma_a=380.0, tau_a=219.0, delta_deg=90, sigma_m=100.0),
        "op_other_life": entry(lim, 2e6, sigma_a=380.0, tau_a=219.0, delta_deg=60),
    }
    rows = np_sensitivity({"cases": {}, "runouts": runouts})
    ok = [r for r in rows if r["status"] == "ok"]
    assert len(ok) == 1 and ok[0]["n_IP"] == 1 and ok[0]["n_OP"] == 1
    expected = np.hypot(420, np.sqrt(3) * 231 * 420 / 400 * 1.02) / np.hypot(400, np.sqrt(3) * 231)
    assert ok[0]["eta_NP"] == pytest.approx(expected)
    assert abs(ok[0]["lam"] / ok[0]["lam_IP"] - 1) <= LAM_TOL
    skipped = [r for r in rows if r["status"] == "skipped"]
    assert len(skipped) == 3
    assert all("no in-phase path" in r["reason"] for r in skipped)

    mixed = {
        "a": entry(lim, 1e6, sigma_a=480.0, tau_a=277.0, delta_deg=0),
        "b": entry(lim, 1e6, sigma_a=230.0, tau_a=133.0, delta_deg=0),
        "c": entry(lim, 1e6, sigma_a=470.0, tau_a=271.0, delta_deg=90),
    }
    (row,) = np_sensitivity({"runouts": mixed})
    assert row["status"] == "skipped" and "mixed series" in row["reason"]


def test_only_declared_observations_are_used():
    runouts = {
        "ip": entry("run-out", 1e6, sigma_a=400.0, tau_a=231.0, delta_deg=0),
        "op": entry("run-out", 1e6, sigma_a=420.0, tau_a=242.0, delta_deg=90),
    }
    assert np_sensitivity({"cases": {}, "runouts": runouts}) == []


def test_committed_results_are_current():
    """examples/data/np_sensitivity/np_sensitivity.csv matches the workbooks and the code."""
    import importlib.util
    import pathlib

    path = pathlib.Path(__file__).resolve().parents[1] / "examples" / "np_sensitivity.py"
    spec = importlib.util.spec_from_file_location("np_sensitivity_example", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main(["check"]) == 0


def test_bootstrap_leaves_out_single_amplitude_resamples():
    """Tests at few load levels: a resample at one amplitude has slope 0 up to rounding noise,
    whose sign must not decide whether it enters the interval (it differed between NumPy
    versions). Such resamples are left out, so the interval is the same on every platform."""
    from multifat.eval.np_sensitivity import _finite_life

    lives = np.array([1e4, 3e4, 1e5, 3e5, 1e6, 3e6, 1e7])
    amps = np.array([300.0, 300.0, 260.0, 260.0, 230.0, 230.0, 200.0])
    ip = np.column_stack([lives, amps])
    op = np.column_stack([lives * 1.3, amps])
    row = _finite_life(ip, op, 1e6, 400, 0)
    rng = np.random.default_rng(0)
    expected = 0
    for _ in range(400):
        r_ip, r_op = ip[rng.integers(0, 7, 7)], op[rng.integers(0, 7, 7)]
        if all(np.ptp(np.log(r[:, k])) > 0 for r in (r_ip, r_op) for k in (0, 1)):
            expected += 1  # every resample with two amplitudes has a negative slope here
    assert row["n_boot_valid"] == expected


def test_common_slope_ratio_of_parallel_series_and_slope_test():
    """Parallel exact Basquin series: eta = 0.9 at every life, with lives that do not reach 1e6."""
    lives = np.geomspace(4e4, 3e5, 6)  # 0.9 decades: the N_ref rule skips this pair
    cases = basquin_series(900.0, -0.06, 0.577, 0, lives, "ip")
    cases |= basquin_series(810.0, -0.06, 0.577, 90, lives * 1.7, "op")
    (row,) = np_sensitivity({"cases": cases}, n_boot=200)
    assert row["status"] == "skipped"
    (row,) = np_sensitivity({"cases": cases}, n_boot=200, method="common_slope")
    assert row["status"] == "ok" and row["eta_NP"] == pytest.approx(0.9, rel=1e-9)
    assert row["b_common"] == pytest.approx(-0.06, rel=1e-9)
    assert row["eta_low"] == pytest.approx(0.9, rel=1e-9)
    assert row["eta_high"] == pytest.approx(0.9, rel=1e-9)
    # separate lines at the middle of the common lives agree for parallel series
    assert row["eta_overlap"] == pytest.approx(0.9, rel=1e-9)


def test_common_slope_refuses_different_slopes():
    rng = np.random.default_rng(1)
    lives = np.geomspace(1e4, 1e6, 10)
    cases = basquin_series(900.0, -0.05, 0.5, 0, lives, "ip")
    cases |= basquin_series(1400.0, -0.12, 0.5, 90, lives, "op")
    for entry in cases.values():  # small scatter, so the F test has a residual
        entry["meta"]["Nf_cycles"] *= float(np.exp(rng.normal(0.0, 0.05)))
    (row,) = np_sensitivity({"cases": cases}, n_boot=50, method="common_slope")
    assert row["status"] == "skipped" and "slopes differ" in row["reason"]
    assert row["p_slope"] < 0.05 and np.isfinite(row["eta_overlap"])


def test_tau_scale_moves_lambda_not_eta():
    """A common factor on tau (outer -> mean radius of a tube) scales lambda of both paths alike."""
    lim = "fatigue limit"
    runouts = {
        "ip": entry(lim, 1e6, sigma_a=400.0, tau_a=231.0, delta_deg=0),
        "op": entry(lim, 1e6, sigma_a=420.0, tau_a=242.55, delta_deg=90),
    }
    (base,) = np_sensitivity({"runouts": runouts})
    (scaled,) = np_sensitivity({"runouts": runouts}, tau_scale=0.93)
    assert scaled["lam"] == pytest.approx(0.93 * base["lam"], abs=1e-3)
    assert scaled["eta_NP"] == pytest.approx(base["eta_NP"], rel=1e-9)  # equal lambda: exact
    with pytest.raises(ValueError):
        np_sensitivity({"runouts": runouts}, method="unknown")
