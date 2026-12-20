"""Tests for relative RMS load error ranking and complexity KPI (issue #57, decision d116)."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from multifat.cli.rank import format_ranking_summary, main as rank_main
from multifat.models.complexity import get_model_complexity
from multifat.models.registry import complexity_table
from multifat.report.ranking import (
    compute_cell_stats,
    evaluate_ranking,
    find_equivalence_classes,
    select_family_candidates,
)


def test_model_complexity_definitions():
    """Verify p_in and p_fit match the review article complexity proposal."""
    expected = {
        # Critical plane
        "MSWT": (1, 3),
        "FIN": (0, 3),
        "FS": (2, 3),
        "SWT": (1, 2),
        "MGSE_ZHU": (1, 3),
        "MDC": (1, 2),
        "MMCCM": (3, 4),
        # Invariant
        "MMMH": (2, 2),
        "MATSUBARA": (1, 2),  # static strength for sigma_T = 1.84 Su (d118)
        "GAM": (2, 2),
        "VHN": (3, 2),
        "TVEIT2025": (0, 4),
        # Integral
        "CAIM": (2, 2),
        "BP": (2, 2),
        "MOREL": (2, 3),
        # Energy
        "EK": (1, 2),
        "SWTD": (1, 2),
    }
    for model_name, (exp_pin, exp_pfit) in expected.items():
        comp = get_model_complexity(model_name)
        assert comp.p_in == exp_pin, f"{model_name}: expected p_in={exp_pin}, got {comp.p_in}"
        assert comp.p_fit == exp_pfit, f"{model_name}: expected p_fit={exp_pfit}, got {comp.p_fit}"


def test_complexity_table():
    """Verify registry.complexity_table produces all registered models."""
    tbl = complexity_table()
    assert len(tbl) >= 50
    methods = {row["Method"] for row in tbl}
    assert "FIN" in methods
    assert "MSWT" in methods
    assert "CAIM" in methods


def test_compute_cell_stats():
    """Verify cell-level bias, sd, rms, w10, noncons calculations."""
    errs_a = np.array([0.05, -0.05, 0.10, -0.15])
    df = pd.DataFrame(
        {
            "Material": ["Mat1"] * 4 + ["Mat1"] * 2,
            "Method": ["M1"] * 4 + ["M1"] * 2,
            "Flag": [1, 1, 1, 1, 0, 0],
            "Error_load": list(errs_a) + [0.01, -0.02],
        }
    )
    cell = compute_cell_stats(df, min_tests=3)
    assert len(cell) == 1
    row = cell.iloc[0]
    assert row["n"] == 4
    assert np.isclose(row["bias"], np.mean(errs_a))
    assert np.isclose(row["sd"], np.std(errs_a, ddof=1))
    assert np.isclose(row["rms"], math.sqrt(np.mean(errs_a**2)))
    # exp(0.05)-1 = 0.051 <= 0.1, exp(-0.05)-1 = -0.048 <= 0.1, exp(0.1)-1 = 0.105 > 0.1, exp(-0.15)-1 = -0.139 > 0.1
    # So 2 of 4 within 10%
    assert np.isclose(row["w10"], 0.5)
    # noncons: e < -ln(1.1) approx -0.0953. Here -0.15 < -0.0953, so 1 of 4.
    assert np.isclose(row["noncons"], 0.25)
    # design rms
    assert np.isclose(row["rms_design"], math.sqrt(np.mean([0.01**2, (-0.02) ** 2])))


def test_equivalence_classes():
    """Verify detection of methods with identical assessment errors."""
    df = pd.DataFrame(
        {
            "Material": ["Mat1"] * 4 + ["Mat1"] * 4,
            "Method": ["M1"] * 4 + ["M2"] * 4,
            "Flag": [1] * 8,
            "Error_load": [0.05, -0.02, 0.08, -0.04] * 2,
        }
    )
    cell = compute_cell_stats(df, min_tests=3)
    equiv = find_equivalence_classes(cell)
    assert len(equiv) == 1
    assert sorted(equiv[0]) == ["M1", "M2"]


def test_family_selection_1se_and_complexity():
    """Verify 1-SE candidate filter and simplest-model selection."""
    ranking = pd.DataFrame(
        [
            {
                "Method": "COMPLEX_BEST",
                "Family": "Critical plane",
                "Z": -0.40,
                "SE": 0.05,
                "K": 5,
                "p_in": 3,
                "p_fit": 4,
            },
            {
                "Method": "SIMPLE_CANDIDATE",
                "Family": "Critical plane",
                "Z": -0.37,  # within -0.40 + 0.05 = -0.35
                "SE": 0.04,
                "K": 5,
                "p_in": 0,
                "p_fit": 2,
            },
            {
                "Method": "POOR_MODEL",
                "Family": "Critical plane",
                "Z": -0.20,  # exceeds -0.35
                "SE": 0.04,
                "K": 5,
                "p_in": 0,
                "p_fit": 2,
            },
        ]
    )
    sel = select_family_candidates(ranking, min_coverage=4)
    assert len(sel) == 3
    cand_map = dict(zip(sel["Method"], sel["Candidate_1SE"]))
    picked_map = dict(zip(sel["Method"], sel["Selected"]))

    assert cand_map["COMPLEX_BEST"] is True
    assert cand_map["SIMPLE_CANDIDATE"] is True
    assert cand_map["POOR_MODEL"] is False

    # SIMPLE_CANDIDATE has p_in=0, p_fit=2 vs 3, 4, so it is selected
    assert picked_map["SIMPLE_CANDIDATE"] is True
    assert picked_map["COMPLEX_BEST"] is False


def test_evaluate_ranking_full(tmp_path):
    """Verify evaluate_ranking and CLI tool execution."""
    materials = ["MatA", "MatB", "MatC", "MatD"]
    methods = ["FIN", "FS", "MSWT", "CAIM", "BP"]
    rows = []
    rng = np.random.default_rng(42)

    from multifat.models.references import IMPLEMENTATION_REVISION

    for mat in materials:
        for meth in methods:
            errs = rng.normal(loc=0.02, scale=0.08, size=6)
            for e in errs:
                rows.append(
                    {
                        "Material": mat,
                        "Method": meth,
                        "Flag": 1,
                        "Error_load": e,
                        "Nf_exp": 1e5,
                        "CP_value": 300.0,
                        "Implementation_revision": IMPLEMENTATION_REVISION,
                    }
                )
            d_errs = rng.normal(loc=0.0, scale=0.04, size=3)
            for e in d_errs:
                rows.append(
                    {
                        "Material": mat,
                        "Method": meth,
                        "Flag": 0,
                        "Error_load": e,
                        "Nf_exp": 1e5,
                        "CP_value": 300.0,
                        "Implementation_revision": IMPLEMENTATION_REVISION,
                    }
                )

    df = pd.DataFrame(rows)
    res = evaluate_ranking(df, min_tests=3, min_coverage=3, n_boot=100)

    assert not res.method_ranking.empty
    assert not res.family_selection.empty
    summary_text = format_ranking_summary(res)
    assert "MULTIFAT CRITERIA RANKING & COMPLEXITY REPORT" in summary_text

    # Test multifat-rank CLI
    res_dir = tmp_path / "results"
    res_dir.mkdir()
    df.to_csv(res_dir / "FIN_MatA.csv", index=False)
    out_dir = tmp_path / "out_ranking"

    rank_main([str(res_dir), "--out-dir", str(out_dir), "--min-tests", "3", "--min-coverage", "1"])
    assert (out_dir / "summary_ranking.csv").exists()
    assert (out_dir / "family_selection.csv").exists()
    assert (out_dir / "ranking_cell_stats.csv").exists()

    # Test multifat-compare with --rank
    from multifat.cli.compare import main as compare_main

    comp_out = tmp_path / "out_compare"
    compare_main(
        [
            "--results_dir",
            str(res_dir),
            "--out_dir",
            str(comp_out),
            "--rank",
            "--rank-min-tests",
            "3",
            "--rank-min-coverage",
            "1",
        ]
    )
    assert (comp_out / "summary_ranking.csv").exists()
    assert (comp_out / "family_selection.csv").exists()


def test_loading_type_breakdown_and_life_view_metrics():
    """Verify per-loading-type error share and life-view stats (n_inf_pred, f3) for issue #37."""
    from multifat.report.ranking import compute_cell_stats, compute_loading_type_stats

    df = pd.DataFrame(
        [
            {
                "Method": "MOREL",
                "Material": "Mat1",
                "Flag": 1,
                "Loading_type": "Tensile",
                "Error_load": 0.05,
                "Nf_exp": 1e5,
                "Nf_expected": 1.2e5,  # within factor of 3
            },
            {
                "Method": "MOREL",
                "Material": "Mat1",
                "Flag": 1,
                "Loading_type": "Tensile",
                "Error_load": -0.05,
                "Nf_exp": 1e5,
                "Nf_expected": 5e5,  # outside factor of 3
            },
            {
                "Method": "MOREL",
                "Material": "Mat1",
                "Flag": 1,
                "Loading_type": "Multiaxial non-proportional",
                "Error_load": -0.30,
                "Nf_exp": 1e5,
                "Nf_expected": float("inf"),  # infinite prediction
            },
        ]
    )

    cells = compute_cell_stats(df, min_tests=3)
    assert len(cells) == 1
    assert cells.iloc[0]["n_inf_pred"] == 1
    assert cells.iloc[0]["f3"] == pytest.approx(1.0 / 3.0)

    lt = compute_loading_type_stats(df)
    assert len(lt) == 2
    assert lt["sq_err_share"].sum() == pytest.approx(1.0)
    nonprop = lt[lt["Loading_type"] == "Multiaxial non-proportional"].iloc[0]
    assert nonprop["n_inf_pred"] == 1
    assert nonprop["f3"] == pytest.approx(0.0)
    assert nonprop["sq_err_share"] > 0.90


def _synthetic_cells(seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for k in range(8):
        base = rng.uniform(0.08, 0.2)  # difficulty of the dataset, shared by every method
        for m, scale in (("A", 0.9), ("B", 1.0), ("C", 1.1), ("D", 1.3)):
            if m == "D" and k > 4:
                continue  # D covers five datasets
            rms = scale * base * (1.0 + 0.02 * rng.standard_normal())
            rows.append({"Method": m, "Material": f"M{k}", "rms": abs(rms)})
    cells = pd.DataFrame(rows)
    cells["z"] = np.log(cells["rms"] / cells.groupby("Material")["rms"].transform("median"))
    return cells


def test_paired_dataset_bootstrap():
    """d137: Z on the full sample equals the ranking Z; pairs are antisymmetric and P in [0, 1]."""
    from multifat.report.ranking import paired_dataset_bootstrap

    cells = _synthetic_cells()
    paired = paired_dataset_bootstrap(cells, min_coverage=5, seed=0, n_boot=500)
    se = paired.se.set_index("Method")
    assert list(se.index) == ["A", "B", "C", "D"]
    expected = cells.groupby("Method")["z"].mean()
    assert np.allclose(se["Z"], expected.loc[se.index])
    assert (se["SE_dataset"] > 0).all() and se.loc["D", "K"] == 5
    ab = paired.pairs.set_index(["Method_A", "Method_B"]).loc[("A", "B")]
    assert ab["dZ"] == pytest.approx(se.loc["A", "Z"] - se.loc["B", "Z"])  # same datasets
    # D covers five datasets: its pairs are compared on those five only
    cd = paired.pairs.set_index(["Method_A", "Method_B"]).loc[("C", "D")]
    zc = cells[cells.Method == "C"].set_index("Material")["z"]
    zd = cells[cells.Method == "D"].set_index("Material")["z"]
    assert cd["K_shared"] == 5 and cd["dZ"] == pytest.approx((zc.loc[zd.index] - zd).mean())
    assert 0.0 <= ab["P_A_better"] <= 1.0 and ab["K_shared"] == 8
    # A is better than B on every dataset by construction (0.9 vs 1.0 scale, small noise)
    assert ab["P_A_better"] > 0.9
    # the same seed gives the same resamples
    again = paired_dataset_bootstrap(cells, min_coverage=5, seed=0, n_boot=500)
    assert again.se.equals(paired.se) and again.pairs.equals(paired.pairs)
    assert paired_dataset_bootstrap(cells, min_coverage=9).se.empty


def test_measured_life_cut_filters_only_assessed_short_life_failures():
    """Issue #14: optional measured-life cut filters statistics on Nf_exp, never predicted life."""
    from multifat.report.ranking import evaluate_ranking, filter_measured_life

    df = pd.DataFrame(
        [
            # Design row below 1e4 must stay untouched
            {
                "Method": "FIN",
                "Material": "Mat1",
                "Flag": 0,
                "Error_load": 0.01,
                "Nf_exp": 2000.0,
                "Nf_expected": 2100.0,
            },
            # Assessed failure below 1e4 -> dropped by min_life=1e4
            {
                "Method": "FIN",
                "Material": "Mat1",
                "Flag": 1,
                "Error_load": 0.50,
                "Nf_exp": 2500.0,
                "Nf_expected": 5e5,
            },
            # Assessed failures >= 1e4 (even if predicted life < 1e4) -> kept
            {
                "Method": "FIN",
                "Material": "Mat1",
                "Flag": 1,
                "Error_load": 0.05,
                "Nf_exp": 1.0e4,
                "Nf_expected": 5000.0,
            },
            {
                "Method": "FIN",
                "Material": "Mat1",
                "Flag": 1,
                "Error_load": -0.05,
                "Nf_exp": 5.0e4,
                "Nf_expected": 4.5e4,
            },
            {
                "Method": "FIN",
                "Material": "Mat1",
                "Flag": 1,
                "Error_load": 0.02,
                "Nf_exp": 2.0e5,
                "Nf_expected": 2.1e5,
            },
            # Fatigue-limit row (no Nf_exp) -> kept untouched
            {
                "Method": "FIN",
                "Material": "MatLim",
                "Flag": 1,
                "Error_load": 0.03,
                "Nf_exp": np.nan,
                "Nf_expected": np.nan,
            },
        ]
    )

    filtered = filter_measured_life(df, 1e4)
    assert len(filtered) == 5
    assert (filtered["Flag"] == 0).sum() == 1
    assert filtered[filtered["Material"] == "MatLim"].shape[0] == 1

    uncut = evaluate_ranking(df, min_tests=3, min_coverage=1, n_boot=50)
    cut = evaluate_ranking(df, min_tests=3, min_coverage=1, n_boot=50, min_life=1e4)
    assert uncut.min_life is None and cut.min_life == pytest.approx(1e4)
    assert int(uncut.cell_stats.iloc[0]["n"]) == 4
    assert int(cut.cell_stats.iloc[0]["n"]) == 3
    assert cut.cell_stats.iloc[0]["rms"] < uncut.cell_stats.iloc[0]["rms"]
    with pytest.raises(ValueError, match="positive finite"):
        filter_measured_life(df, 0.0)
