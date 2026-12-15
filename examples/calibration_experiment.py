"""Calibration experiment of issue #14: author procedures against scatter minimisation (d140).

For the plane constants whose original procedure differs from production, k_FI (Findley 1959,
Eq. 30 from the R = -1 limits) and L_LI (Li et al. 2021, Eqs. 31-32), each criterion is run with
both calibrations:

- ``scatter``: production, scatter minimisation on the R = -1 tension and torsion failures;
- ``author``: the original paper's procedure (``multifat.eval.author_calibration``).

Two assessments are reported for each strategy, with the levels of d139:

- ``within_batch``: calibrated and assessed on the same batch (Flag 1 of an ordinary run);
- ``cross_batch``: constants, design set and master curve of one batch, assessed on another
  (``--design-material``): 42CrMo4 Santus -> Reis and FABEST, Ti6Al4V Meneghetti <-> Berto.

AISI316L is calibrated only: its R = -1 tension failures give no identifiable master curve, so
neither criterion is assessed on it (the constants are still compared). The statistic is the
load-equivalent error Error_load of the assessed failures: n, bias (mean) and RMS, on all the
assessed failures of each run and on those assessed under both strategies (``common_``). The
tests behind a constant are design rows (Flag 0) in its own run, so they never enter the
within-batch statistic; the author Findley constant uses no test, so the torsion failures that
the scatter fit consumes are assessed under ``author`` only, and the ``common_`` columns compare
the two strategies on the same tests.

Usage::

    uv run python examples/calibration_experiment.py <tmp_dir>

writes ``<tmp_dir>/calibration_experiment.csv`` (statistics) and
``<tmp_dir>/calibration_constants.csv`` (constants of every run).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA = REPO_ROOT / "Experimental_Data"
MODELS = ["FIN", "LI"]
CONSTANT = {"FIN": "k_FI", "LI": "L_LI"}
OWN = ["6_42CrMo4_Santus", "1_Ti6Al4V_Meneghetti", "15_Ti6Al4V_Berto", "8_AISI316L"]
TRANSFERS = [
    ("6_42CrMo4_Santus", "14_42CrMo4_Reis"),
    ("6_42CrMo4_Santus", "16_42CrMo4_FABEST"),
    ("1_Ti6Al4V_Meneghetti", "15_Ti6Al4V_Berto"),
    ("15_Ti6Al4V_Berto", "1_Ti6Al4V_Meneghetti"),
]
MODES = ("scatter", "author")


def _run(out: Path, target: str, design: str | None, mode: str) -> None:
    from multifat.cli.pipeline import run_workbook

    run_workbook(
        DATA / f"{target}.xlsx",
        models=MODELS,
        results_dir=out,
        design_workbook=None if design is None else DATA / f"{design}.xlsx",
        calibration_mode=mode,
    )


def _errors(frame: pd.DataFrame) -> pd.Series:
    """Error_load of the assessed failures, indexed by Observation_id."""
    assessed = frame[frame["Flag"] == 1]
    e = pd.to_numeric(assessed["Error_load"], errors="coerce")
    return pd.Series(e.to_numpy(float), index=assessed["Observation_id"]).dropna()


def _stats(e: pd.Series, prefix: str = "") -> dict:
    v = e.to_numpy(float)
    if v.size == 0:
        return {f"{prefix}n": 0, f"{prefix}bias": np.nan, f"{prefix}rms": np.nan}
    return {
        f"{prefix}n": int(v.size),
        f"{prefix}bias": float(v.mean()),
        f"{prefix}rms": float(np.sqrt(np.mean(v**2))),
    }


def run(tmp: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    from multifat.cli.run import transfer_material_id
    from multifat.imp.experimental_data import material_id

    rows, constants = [], []
    jobs = [(t, None) for t in OWN] + list((t, d) for d, t in TRANSFERS)
    for mode in MODES:
        for target, design in jobs:
            out = tmp / mode / (target if design is None else f"{target}_from_{design}")
            _run(out, target, design, mode)
            mat = material_id(target)
            run_id = mat if design is None else transfer_material_id(mat, material_id(design))
            calib = json.loads((out / f"{run_id}_calibration.json").read_text("utf-8"))
            for model in MODELS:
                name = CONSTANT[model]
                constants.append(
                    {
                        "mode": mode,
                        "run": run_id,
                        "constant": name,
                        "value": calib.get("params", {}).get(name, np.nan),
                        "source": calib.get("source", {}).get(name, "")
                        or calib.get("unidentified", {}).get(name, ""),
                    }
                )
                csv = out / f"{model}_{run_id}.csv"
                errors = _errors(pd.read_csv(csv)) if csv.is_file() else pd.Series(dtype=float)
                rows.append(
                    {
                        "mode": mode,
                        "method": model,
                        "target": mat,
                        "design": mat if design is None else material_id(design),
                        "level": "within_batch" if design is None else "cross_batch",
                        "errors": errors,
                    }
                )
    frame = pd.DataFrame(rows)
    # The author Findley constant uses no test, so its own run assesses tests that the scatter
    # fit consumes: the strategies are also compared on the tests both assess ("common_").
    keys = ["method", "target", "design", "level"]
    out_rows = []
    for _, group in frame.groupby(keys):
        common = set.intersection(*(set(e.index) for e in group["errors"]))
        for _, r in group.iterrows():
            e = r["errors"]
            out_rows.append(
                {
                    **{k: r[k] for k in ["mode"] + keys},
                    **_stats(e),
                    **_stats(e[e.index.isin(common)], "common_"),
                }
            )
    return pd.DataFrame(out_rows), pd.DataFrame(constants)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("tmp_dir", type=Path)
    args = parser.parse_args(argv)
    sys.path.insert(0, str(REPO_ROOT))
    stats, constants = run(args.tmp_dir)
    args.tmp_dir.mkdir(parents=True, exist_ok=True)
    stats.to_csv(args.tmp_dir / "calibration_experiment.csv", index=False)
    constants.to_csv(args.tmp_dir / "calibration_constants.csv", index=False)
    with pd.option_context("display.width", 140):
        print(constants.pivot_table(index=["run", "constant"], columns="mode", values="value"))
        print(stats.pivot_table(index=["method", "level", "design", "target"], columns="mode",
                                values=["common_n", "common_rms", "rms"]).round(3))  # fmt: skip
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
