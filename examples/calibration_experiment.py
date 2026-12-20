"""Calibration experiment of issue #14: author procedures against scatter minimisation (d140).

For the plane constants whose original procedure differs from production, ``k_FI`` (Findley 1959,
Eq. 30 from the R = -1 fitted reference strengths ``Sigm1`` and ``Taum1`` at a common reference
life) and ``L_LI`` (Li et al. 2021, Eqs. 31-32), each criterion is run with both calibrations on
every fatigue-life workbook and on the cross-batch transfers:

- ``scatter``: production default, scatter minimisation on the R = -1 tension and torsion failures;
- ``author``: the original paper's procedure (``multifat.eval.author_calibration``).

Two assessments are reported for each strategy, with the levels of d139:

- ``within_batch``: calibrated and assessed on the same batch (Flag 1 of an ordinary run);
- ``cross_batch``: constants, design set and master curve of one batch, assessed on another
  (``--design-material``): 42CrMo4 Santus -> Reis, FABEST, FABEST_bar; Ti6Al4V Meneghetti <-> Berto.

Because Findley's author constant takes its inputs from fitted R = -1 reference strengths in the
``Summary`` rather than directly consuming the R = -1 torsion failures during calibration, those
torsion rows remain Flag = 1 under ``author`` while they are Flag = 0 under ``scatter``. The
primary comparison therefore evaluates both strategies on the **identical held-out Observation_id
set** (the intersection of assessed failures across both strategies, ``common_n``, ``common_bias``,
``common_rms``), and exports the exact held-out IDs to ``calibration_experiment_manifest.json``.

Usage::

    uv run python examples/calibration_experiment.py <out_dir> [--jobs 4]

writes ``<out_dir>/calibration_experiment.csv`` (statistics),
``<out_dir>/calibration_constants.csv`` (constants of every run) and
``<out_dir>/calibration_experiment_manifest.json`` (exact identical held-out Observation_ids).
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA = REPO_ROOT / "Experimental_Data"
MODELS = ["FIN", "LI"]
CONSTANT = {"FIN": "k_FI", "LI": "L_LI"}
OWN = [
    "1_Ti6Al4V_Meneghetti",
    "6_42CrMo4_Santus",
    "8_AISI316L",
    "14_42CrMo4_Reis",
    "15_Ti6Al4V_Berto",
    "16_42CrMo4_FABEST",
    "18_Al7075_T651_Wang",
    "19_42CrMo4_FABEST_bar",
    "23_Al2024_T3_Gates",
    "24_Al6082_T6_Susmel",
    "25_Al7075_T651_Karolczuk",
    "26_Cr5_WorkRoll_Kim",
    "Al7075_T6",
]
TRANSFERS = [
    ("6_42CrMo4_Santus", "14_42CrMo4_Reis"),
    ("6_42CrMo4_Santus", "16_42CrMo4_FABEST"),
    ("6_42CrMo4_Santus", "19_42CrMo4_FABEST_bar"),
    ("1_Ti6Al4V_Meneghetti", "15_Ti6Al4V_Berto"),
    ("15_Ti6Al4V_Berto", "1_Ti6Al4V_Meneghetti"),
]
MODES = ("scatter", "author")


def _run_one(task: tuple[str, str, str | None, str]) -> None:
    out_str, target, design, mode = task
    from multifat.cli.pipeline import run_workbook

    run_workbook(
        DATA / f"{target}.xlsx",
        models=MODELS,
        results_dir=Path(out_str),
        jobs=1,
        design_workbook=None if design is None else DATA / f"{design}.xlsx",
        calibration_mode=mode,
    )


def _errors(frame: pd.DataFrame) -> pd.Series:
    """Error_load of the assessed failures (Flag == 1), indexed by Observation_id."""
    assessed = frame[frame["Flag"] == 1]
    e = pd.to_numeric(assessed["Error_load"], errors="coerce")
    return pd.Series(e.to_numpy(float), index=assessed["Observation_id"].astype(str)).dropna()


def _stats(e: pd.Series, prefix: str = "") -> dict:
    v = e.to_numpy(float)
    if v.size == 0:
        return {f"{prefix}n": 0, f"{prefix}bias": np.nan, f"{prefix}rms": np.nan}
    return {
        f"{prefix}n": int(v.size),
        f"{prefix}bias": float(v.mean()),
        f"{prefix}rms": float(np.sqrt(np.mean(v**2))),
    }


def run(tmp: Path, *, jobs: int = 1) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    from multifat.cli.run import transfer_material_id
    from multifat.imp.experimental_data import material_id

    rows, constants = [], []
    jobs_list = [(t, None) for t in OWN] + [(t, d) for d, t in TRANSFERS]
    tasks = [
        (
            str(tmp / mode / (target if design is None else f"{target}_from_{design}")),
            target,
            design,
            mode,
        )
        for mode in MODES
        for target, design in jobs_list
    ]
    if jobs > 1:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(_run_one, tasks))
    else:
        for task in tasks:
            _run_one(task)

    for out_str, target, design, mode in tasks:
        out = Path(out_str)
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
    # Findley's author constant uses fitted R = -1 reference strengths rather than fitting on the
    # torsion rows, so those rows remain Flag = 1 under author while Flag = 0 under scatter.
    # Both strategies are compared on their identical held-out Observation_id intersection.
    keys = ["method", "target", "design", "level"]
    out_rows = []
    held_out_manifest: dict[str, dict] = {}
    for group_key, group in frame.groupby(keys):
        common = sorted(set.intersection(*(set(e.index) for e in group["errors"])))
        manifest_key = "|".join(str(x) for x in group_key)
        held_out_manifest[manifest_key] = {
            "method": str(group_key[0]),
            "target": str(group_key[1]),
            "design": str(group_key[2]),
            "level": str(group_key[3]),
            "identical_held_out_n": len(common),
            "identical_held_out_observation_ids": common,
            "per_mode_n": {str(r["mode"]): int(len(r["errors"])) for _, r in group.iterrows()},
        }
        for _, r in group.iterrows():
            e = r["errors"]
            out_rows.append(
                {
                    **{k: r[k] for k in ["mode"] + keys},
                    **_stats(e),
                    **_stats(e[e.index.isin(common)], "common_"),
                }
            )
    manifest = {
        "schema": "multifat-calibration-experiment-manifest/1",
        "findley_author_input_role": "fitted_reference_strengths",
        "comparison_rule": (
            "identical held-out Observation_id intersection across scatter and author modes"
        ),
        "groups": held_out_manifest,
    }
    return pd.DataFrame(out_rows), pd.DataFrame(constants), manifest


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    sys.path.insert(0, str(REPO_ROOT))
    stats, constants, manifest = run(args.out_dir, jobs=args.jobs)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    stats.to_csv(args.out_dir / "calibration_experiment.csv", index=False)
    constants.to_csv(args.out_dir / "calibration_constants.csv", index=False)
    (args.out_dir / "calibration_experiment_manifest.json").write_text(
        json.dumps(manifest, indent=1, sort_keys=True), encoding="utf-8"
    )
    with pd.option_context("display.width", 140):
        print(constants.pivot_table(index=["run", "constant"], columns="mode", values="value"))
        print(
            stats.pivot_table(
                index=["method", "level", "design", "target"],
                columns="mode",
                values=["common_n", "common_rms", "rms"],
            ).round(3)
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
