"""Optional statistics on failures with a measured life of at least N cycles (issue #14)."""

import pandas as pd
import pytest

from multifat.cli import compare
from multifat.models.references import IMPLEMENTATION_REVISION


def _rows():
    # (Flag, measured life, life error, load error)
    data = [
        (0, 5.0e3, 0.5, 0.05),
        (1, 2.0e3, 1.2, 0.30),
        (1, 9.9e3, -0.8, -0.10),
        (1, 1.0e4, 0.4, 0.02),
        (1, 3.0e5, -0.2, -0.04),
        (2, 1.0e3, 9.0, 0.90),  # run-out: never in the statistics
    ]
    return pd.DataFrame(
        [
            {
                "Material": "Demo",
                "Method": "FIN",
                "Method_family": "cp_methods",
                "Metric_mode": "Nf",
                "Flag": flag,
                "Nf_exp": life,
                "Nf_expected": life,
                "CP_value": 100.0,
                "DP_fit": 100.0,
                "Error_ln": e_ln,
                "Error_load": e_load,
                "Implementation_revision": IMPLEMENTATION_REVISION,
            }
            for flag, life, e_ln, e_load in data
        ]
    )


def test_subset_keeps_measured_lives_at_or_above_the_cut():
    kept = compare.measured_life_subset(_rows(), 1e4)
    assert sorted(kept.Nf_exp) == [1.0e4, 3.0e5]
    with pytest.raises(ValueError):
        compare.measured_life_subset(_rows(), 0.0)
    with pytest.raises(ValueError):
        compare.measured_life_subset(_rows().drop(columns="Nf_exp"), 1e4)


def _run(tmp_path, monkeypatch, extra):
    monkeypatch.setattr(compare, "collect_all_results", lambda path: _rows())
    monkeypatch.setattr(compare, "write_faber_style_file", lambda *args: None)
    monkeypatch.setattr(compare, "write_stats_table_with_styles", lambda **kwargs: None)
    for name in (
        "plot_boxplot_errors",
        "plot_normal_curves",
        "plot_expected_vs_experimental",
        "plot_dp_point_vs_fit",
    ):
        monkeypatch.setattr(compare, name, lambda **kwargs: None)
    out = tmp_path / "Comparison"
    args = ["--results_dir", str(tmp_path), "--out_dir", str(out), "--plot-kind", "life"]
    compare.main([*args, *extra])
    return out


def test_compare_writes_the_cut_statistics_beside_the_full_ones(tmp_path, monkeypatch):
    full = pd.read_csv(_run(tmp_path / "a", monkeypatch, []) / "summary_error_stats.csv")
    out = _run(tmp_path / "b", monkeypatch, ["--min-measured-life", "1e4"])
    # the full statistics are unchanged by the option
    pd.testing.assert_frame_equal(pd.read_csv(out / "summary_error_stats.csv"), full)
    cut = pd.read_csv(out / "summary_error_stats_min_life.csv").set_index("Metric")
    assert set(cut.Min_measured_life) == {1e4}
    # failures at or above 1e4 cycles: 1e4 and 3e5 (the design row at 5e3 and the run-out drop)
    assert cut.loc["Error_load", "n"] == 2
    assert cut.loc["Error_load", "Error_mean"] == pytest.approx(-0.01)
    roles = pd.read_csv(out / "summary_error_stats_min_life_by_role.csv")
    assert set(roles.Observation_role) == {"assessment"}
    note = (out / "min_life_definition.txt").read_text(encoding="utf-8")
    assert "minimum measured life: 10000 cycles" in note
    assert "rows kept: 2 of 5" in note


def test_without_the_option_no_cut_file_is_written(tmp_path, monkeypatch):
    out = _run(tmp_path, monkeypatch, [])
    assert not (out / "summary_error_stats_min_life.csv").exists()
