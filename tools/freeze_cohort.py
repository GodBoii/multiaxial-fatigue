"""Freeze a comparison cohort (the v15 article benchmark) from one pipeline run (decision d155).

The cohort pins what a comparison stands on: the commit, the implementation revision, the
calibration mode, every workbook with its bytes, overlay, design-basis declaration and dataset
fingerprint, and, test by test, which method assessed which observation. Direct comparisons are
then recomputed from this snapshot only, on the observations every compared method assesses
(per comparison), never from the live gallery.

Usage:
    uv run python tools/freeze_cohort.py freeze RESULTS_DIR [--out examples/data/v15_cohort]
    uv run python tools/freeze_cohort.py tables [--cohort examples/data/v15_cohort]
                                                [--methods FS,MWCM,...]

``RESULTS_DIR`` is the output of ``multifat-pipeline`` on the homepage ranking materials
(``examples/homepage_data.RANKING_MATERIALS``) with ``--models all``, run at a clean commit.

Outputs (``freeze``):
  - ``cohort.json``: provenance of the snapshot;
  - ``assessments.csv``: one row per (method, observation) of the life results (Flag 0-3) and of
    the fatigue-index results, with the errors needed by the tables;
  - ``exclusions.csv``: observations outside every statistic, with the reason (import
    exclusions, run-outs, design rows, out of scope);
  - ``coverage.csv``: per material and method, assessed observations against the observations
    assessed by any method.

``tables`` writes, under ``<cohort>/tables``, the ranking statistics and the paired bootstrap of
one comparison (all ranked methods by default, or ``--methods``), computed on the observations
that every method of the comparison assesses, material by material, with the coverage.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from multifat.models.references import IMPLEMENTATION_REVISION, ranking_hold  # noqa: E402

OUT = ROOT / "examples" / "data" / "v15_cohort"
LIFE_COLUMNS = [
    "Material", "Method", "Observation_id", "Specimen_id", "Test_status", "Loading_type", "Flag",
    "Validation_level", "Nf_exp", "Nf_expected", "Nf_native", "Error_load", "Error_ln",
    "Error_log10_dp",
]  # fmt: skip


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _workbooks(materials) -> list[dict]:
    from multifat.cli import run as runmod
    from multifat.imp.design_basis import declaration_path
    from multifat.imp.overlays import overlay_path
    from multifat.report.subsets import dataset_fingerprint

    out = []
    for material in sorted(materials):
        path = runmod.workbook_path(material)
        data, resolved = runmod.load_material(material)
        block = data[resolved]
        overlay = overlay_path(path)
        basis = declaration_path(path)
        out.append(
            {
                "material": resolved,
                "workbook": path.name,
                "sha256": _sha256(path),
                "overlay": None if overlay is None else overlay.name,
                "overlay_sha256": None if overlay is None else _sha256(overlay),
                "design_basis": None if basis is None else basis.name,
                "dataset_fingerprint": dataset_fingerprint(block),
                "failures": len(block["cases"]),
                "runouts": len(block["runouts"]),
                "import_exclusions": len(block.get("excluded_observations") or []),
            }
        )
    return out


def _life_rows(results: Path) -> pd.DataFrame:
    frames = []
    for path in sorted(results.glob("*.csv")):
        head = pd.read_csv(path, nrows=0)
        if not {"Method", "Material", "Flag", "Observation_id"} <= set(head.columns):
            continue
        frame = pd.read_csv(path)
        if frame.empty:
            continue
        method = str(frame["Method"].iloc[0])
        if (
            method.endswith("_ext")
            or ranking_hold(method)
            or "_from_" in str(frame["Material"].iloc[0])
        ):
            continue
        frames.append(frame.reindex(columns=LIFE_COLUMNS))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=LIFE_COLUMNS)


def _limit_rows(results: Path) -> pd.DataFrame:
    frames = []
    for path in sorted((results / "FatigueLimit").glob("*_FI.csv")):
        frame = pd.read_csv(path)
        if frame.empty:
            continue
        method = str(frame["Method"].iloc[0])
        if method.endswith("_ext") or ranking_hold(method):
            continue
        frame = frame.rename(columns={"N_ref": "Nf_exp"})
        frame["Error_load"] = np.log1p(pd.to_numeric(frame["FI_load"], errors="coerce"))
        frame["Flag"] = np.where(
            frame["Validation_level"] == "design", 0,
            np.where(frame["Validation_level"] == "out_of_scope", 3, 1),
        )  # fmt: skip
        frame["Observation_id"] = frame["Material"] + ":" + frame["Specimen_id"].astype(str)
        frame["Test_status"] = "fatigue limit"
        frames.append(frame.reindex(columns=LIFE_COLUMNS))
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=LIFE_COLUMNS)


REASONS = {0: "design row (master curve, fitted or supplied constant)", 2: "run-out (censored)",
           3: "out of the method's scope (polygonal path, d151)"}  # fmt: skip


def freeze(results: Path, out: Path) -> dict:
    from examples.homepage_data import RANKING_MATERIALS

    life, limits = _life_rows(results), _limit_rows(results)
    rows = pd.concat([life.assign(View="life"), limits.assign(View="fatigue_index")])
    rows = rows[rows["Material"].isin(RANKING_MATERIALS)]  # the cohort scope (d155)
    materials = sorted(rows["Material"].dropna().unique())
    out.mkdir(parents=True, exist_ok=True)
    rows.to_csv(out / "assessments.csv", index=False)

    exclusions = []
    from multifat.cli import run as runmod

    for material in materials:
        data, resolved = runmod.load_material(material)
        for item in data[resolved].get("excluded_observations") or []:
            exclusions.append(
                {"Material": resolved, "Specimen_id": item.get("specimen_id"),
                 "Method": "(all)", "Reason": f"import: {item.get('reason')}"}
            )  # fmt: skip
    flagged = rows[rows["Flag"].isin(list(REASONS))]
    for (material, flag, specimen), group in flagged.groupby(["Material", "Flag", "Specimen_id"]):
        methods = sorted(group["Method"].unique())
        exclusions.append(
            {"Material": material, "Specimen_id": specimen,
             "Method": "(all)" if len(methods) == rows[rows.Material == material].Method.nunique()
             else ",".join(methods), "Reason": REASONS[int(flag)]}
        )  # fmt: skip
    pd.DataFrame(exclusions).to_csv(out / "exclusions.csv", index=False)

    assessed = rows[rows["Flag"] == 1]
    union = assessed.groupby("Material")["Observation_id"].nunique()
    coverage = (
        assessed.groupby(["Material", "Method"])["Observation_id"].nunique().rename("n_assessed")
    ).reset_index()
    coverage["n_any_method"] = coverage["Material"].map(union)
    coverage["coverage"] = coverage["n_assessed"] / coverage["n_any_method"]
    coverage.to_csv(out / "coverage.csv", index=False)

    meta = {
        "frozen": pd.Timestamp.now("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"),
        "commit": _git("rev-parse", "HEAD"),
        "dirty": bool(_git("status", "--porcelain", "--", "src", "Experimental_Data")),
        "implementation_revision": IMPLEMENTATION_REVISION,
        "calibration_mode": "scatter (default; author mode not used)",
        "results_dir": str(results.name),
        "held_methods": "TVEIT2025 (RANKING_HOLD, d154)",
        "methods": sorted(rows["Method"].unique()),
        "workbooks": _workbooks(materials),
        "comparison_rule": "per comparison: the observations every compared method assesses "
        "(Flag 1), material by material; cross-batch transfers excluded",
    }
    (out / "cohort.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
    return {"materials": len(materials), "methods": len(meta["methods"]), "rows": len(rows)}


def shared_rows(rows: pd.DataFrame, methods) -> pd.DataFrame:
    """Rows of ``methods`` restricted, material by material, to the shared observations.

    In each material the compared methods present there are compared on the observations every
    one of them assesses (Flag 1). A method with a non-finite load error on any of its assessed
    tests of a material leaves that material (d125) instead of shrinking the others' set.
    """
    methods = set(methods)
    assessed = rows[(rows["Flag"] == 1) & rows["Method"].isin(methods)].copy()
    assessed["_e"] = pd.to_numeric(assessed["Error_load"], errors="coerce")
    keep = []
    for _, group in assessed.groupby("Material"):
        complete = group.groupby("Method")["_e"].apply(lambda e: bool(np.isfinite(e).all()))
        group = group[group["Method"].isin(complete[complete].index)]
        if group.empty:
            continue
        sets = [set(g["Observation_id"]) for _, g in group.groupby("Method")]
        keep.append(group[group["Observation_id"].isin(set.intersection(*sets))])
    if not keep:
        return assessed.iloc[:0].drop(columns="_e")
    return pd.concat(keep, ignore_index=True).drop(columns="_e")


def tables(cohort: Path, methods=None) -> dict:
    from multifat.report.ranking import evaluate_ranking, write_paired_bootstrap

    rows = pd.read_csv(cohort / "assessments.csv")
    rows = rows[rows["View"] == "life"]
    if methods is None:
        methods = sorted(rows["Method"].unique())
    shared = shared_rows(rows, methods)
    target = cohort / "tables"
    target.mkdir(parents=True, exist_ok=True)
    res = evaluate_ranking(shared.assign(Flag=1), min_tests=3, min_coverage=4)
    res.method_ranking.to_csv(target / "method_ranking.csv", index=False)
    res.cell_stats.drop(columns=["_errors"]).to_csv(target / "cell_stats.csv", index=False)
    write_paired_bootstrap(res.paired_bootstrap, target)
    cov = shared.groupby("Material")["Observation_id"].nunique().rename("n_shared").reset_index()
    cov.to_csv(target / "shared_coverage.csv", index=False)
    (target / "comparison.json").write_text(
        json.dumps({"methods": list(methods), "materials": sorted(shared.Material.unique())},
                   indent=1) + "\n", encoding="utf-8",
    )  # fmt: skip
    return {"methods": len(methods), "materials": shared.Material.nunique(), "rows": len(shared)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("results", type=Path)
    f.add_argument("--out", type=Path, default=OUT)
    t = sub.add_parser("tables")
    t.add_argument("--cohort", type=Path, default=OUT)
    t.add_argument("--methods", default=None)
    args = parser.parse_args()
    if args.command == "freeze":
        print(freeze(args.results, args.out))
    else:
        methods = None if args.methods is None else args.methods.split(",")
        print(tables(args.cohort, methods))


if __name__ == "__main__":
    main()
