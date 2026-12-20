"""Build the life workbook 23_Al2024_T3_Gates from Gates & Fatemi (2017).

Source: Gates NR, Fatemi A. On the consideration of normal and shear stress interaction in
multiaxial fatigue damage analysis. Int J Fatigue 2017;100:322-336,
doi:10.1016/j.ijfatigue.2017.03.042. Table 1 (p. 324) and Table 2 (p. 325) are transcribed in
Experimental_Data/sources/Gates2017/al2024_t3_table2.csv; this script turns that transcription
into the multifat workbook.

Scope (decision d143, following d142): 2024-T3 aluminium alloy, thin-walled tubes (outer 29 mm,
inner 26 mm), fully reversed constant-amplitude tests:

  - Dataset: the 48 single-harmonic tests of Table 2 (uniaxial 12, of which 3 run-outs; torsion 15;
    in-phase 6; 90 deg out-of-phase 7; cyclic torsion with static axial stress, STSA, 8), then the
    4 "Tri" tests, which follow the triangular path of Fig. 5 in the shear-axial plane: one period
    visits (-sigma_a, 0), (sigma_a, tau_a), (sigma_a, -tau_a); the axial stress is held while the
    shear reverses. They name their path in the `Path` column and the `Paths` sheet holds its
    three vertices (decision d153, after d151; appended after the other rows so that those keep
    their order). Vertex times are not given: Fig. 5(a) is normalised and no criterion enabled on
    polygons needs them. Stresses are the outer-surface,
    midlife values of Table 2, including the small stable mean stresses of the three
    strain-controlled uniaxial tests. Life = 3 % change in displacement or rotation amplitude
    (Section 2), entered as "stiffness decrease".
  - Summary: E, nu, Su, Sy and the strain-life constants (on reversals 2Nf) of Table 1. Sigm1 and Taum1 are the authors' Basquin strengths at
    1e6 cycles, sigma_f' (2N)^b and tau_f' (2N)^b0 with the Table 1 constants (repository choice:
    the paper gives no fatigue limits; d142 asks for Basquin strengths at 1e6, and the authors' own
    fits are used rather than a refit).

Usage: uv run python tools/build_gates_al2024.py [transcription.csv] [output.xlsx]
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Experimental_Data" / "sources" / "Gates2017" / "al2024_t3_table2.csv"
OUTPUT = ROOT / "Experimental_Data" / "23_Al2024_T3_Gates.xlsx"
DOI = "10.1016/j.ijfatigue.2017.03.042"
AUTHORS = "Gates NR, Fatemi A."
YEAR = 2017
MATERIAL = "Al2024_T3_Gates"
N_REF = 1e6  # reference life of Sigm1 and Taum1 (d142)
OUTER_D, INNER_D = 29.0, 26.0  # mm, Section 2 and Fig. 2
STRAIN_LIFE = (  # Summary column, transcription quantity (Table 1, reversals 2Nf)
    ("sigma_f (MPa)", "sigma_f_MPa"), ("b_fat (-)", "b_fat"),
    ("epsilon_f (-)", "epsilon_f"), ("c_fat (-)", "c_fat"),
    ("tau_f (MPa)", "tau_f_MPa"), ("b0 (-)", "b0"),
    ("gamma_f (-)", "gamma_f"), ("c0 (-)", "c0"),
)  # fmt: skip
SINGLE_HARMONIC = ("uniaxial", "torsion", "in-phase", "90 OP", "STSA")
PHASE = {"in-phase": 0.0, "90 OP": 90.0}

SUMMARY_HEADERS = [
    "Article DOI / Reference", "Authors", "Article year", "Material name",
    "Young's modulus (MPa)", "Poisson's ratio (-)", "Tensile strength (MPa)",
    "Yield strength (MPa)", "Tensile fatigue limit (MPa)", "Torsional fatigue limit (MPa)",
    "Number of Cycles (cycles)", "Stress ratio R", "Axial fatigue limit loading",
    *(column for column, _ in STRAIN_LIFE),
]  # fmt: skip
DATASET_HEADERS = [
    "Authors", "Article year", "Article DOI / Reference", "Specimen name",
    "Number of cycles to failure", "Run out (Yes/No)", "Failure type (complete rupture/stiffness decrease)",
    "Geometry type (flat/cylindrical/hollow cylinder)", "Notched", "Hole diameter (mm)", "Diameter (mm)",
    "Phase RADIAL load (°)", "Phase AXIAL load (°)", "Phase TORSIONAL load (°)",
    "Mean RADIAL stress  (MPa)", "Amplitute RADIAL stress  (MPa)",
    "Mean AXIAL stress  (MPa)", "Amplitute AXIAL stress  (MPa)", "derived from (AXIAL/BENDING) load",
    "Mean SHEAR stress  (MPa)", "Amplitute SHEAR stress  (MPa)",
    "Observation type (failure/run-out/fatigue limit)", "Path",
]  # fmt: skip
PATH_HEADERS = ["Path", "Vertex", "Radial (MPa)", "Axial (MPa)", "Shear (MPa)"]


def read_transcription(path: Path = SOURCE) -> tuple[dict[str, float], list[dict]]:
    """Material properties (Table 1) and tests (Table 2) of the transcription."""
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith("#")))
    props = {r["quantity"]: float(r["value"]) for r in rows if r["kind"] == "property"}
    tests = [
        dict(
            path=r["path"],
            strain_control=r["strain_control"] == "yes",
            sa=float(r["sigma_a_MPa"]),
            sm=float(r["sigma_m_MPa"]),
            ta=float(r["tau_a_MPa"]),
            N=float(r["N_cycles"]),
            runout=r["runout"] == "yes",
        )
        for r in rows
        if r["kind"] == "test"
    ]
    return props, tests


def basquin_strengths(props: dict[str, float], n_ref: float = N_REF) -> tuple[float, float]:
    """Authors' Basquin strengths at ``n_ref`` cycles: sigma_f' (2N)^b and tau_f' (2N)^b0."""
    sigma = props["sigma_f_MPa"] * (2.0 * n_ref) ** props["b_fat"]
    tau = props["tau_f_MPa"] * (2.0 * n_ref) ** props["b0"]
    return sigma, tau


def build(source: Path = SOURCE, output: Path = OUTPUT) -> dict:
    props, tests = read_transcription(source)
    sigm1, taum1 = (round(v, 1) for v in basquin_strengths(props))

    out = openpyxl.Workbook()
    summary = out.active
    summary.title = "Summary"
    summary.append(SUMMARY_HEADERS)
    values = [props["E_MPa"], props["nu"], props["Su_MPa"], props["Sy_MPa"], sigm1, taum1]
    values += [N_REF, -1, "push-pull", *(props[key] for _, key in STRAIN_LIFE)]
    summary.append([f"doi:{DOI}", AUTHORS, YEAR, MATERIAL, *values])
    summary.append([None] * 3 + ["Average", *values])
    ds = out.create_sheet("Dataset")
    ds.append(DATASET_HEADERS)
    count: dict[str, int] = {}
    kept = [t for t in tests if t["path"] in SINGLE_HARMONIC]
    for t in kept:
        count[t["path"]] = count.get(t["path"], 0) + 1
        name = f"{t['path'].replace(' ', '_').upper()}_{count[t['path']]}"
        axial, shear = t["sa"] != 0.0 or t["sm"] != 0.0, t["ta"] != 0.0
        phase_t = PHASE.get(t["path"], 0.0)
        ds.append([
            AUTHORS, YEAR, f"doi:{DOI}", name, t["N"], "Yes" if t["runout"] else "No",
            "stiffness decrease", "hollow cylinder", "No", INNER_D, OUTER_D,
            "Null", 0 if axial else "Null", phase_t if shear else "Null",
            0, 0, t["sm"], t["sa"], "AXIAL", 0, t["ta"],
            "run-out" if t["runout"] else "failure", None,
        ])  # fmt: skip
    # Triangular paths of Fig. 5 (d153): vertices in (radial, axial, shear), one period
    paths = ws_paths = None
    tri = [t for t in tests if t["path"] == "triangular"]
    for t in tri:
        count["triangular"] = count.get("triangular", 0) + 1
        name = f"TRI_{count['triangular']}"
        path_id = f"TRI_{t['sa']:g}_{t['ta']:g}"
        if ws_paths is None:
            ws_paths, paths = out.create_sheet("Paths"), set()
            ws_paths.append(PATH_HEADERS)
        if path_id not in paths:
            paths.add(path_id)
            vertices = ((-t["sa"], 0.0), (t["sa"], t["ta"]), (t["sa"], -t["ta"]))
            for k, (axial, shear) in enumerate(vertices, start=1):
                ws_paths.append([path_id, k, 0.0, axial, shear])
        # mean and amplitude columns: mid-range and half range of each component (d151)
        ds.append([
            AUTHORS, YEAR, f"doi:{DOI}", name, t["N"], "Yes" if t["runout"] else "No",
            "stiffness decrease", "hollow cylinder", "No", INNER_D, OUTER_D,
            "Null", "Null", "Null", 0, 0, 0.0, t["sa"], "AXIAL", 0.0, t["ta"],
            "run-out" if t["runout"] else "failure", path_id,
        ])  # fmt: skip
    out.save(output)
    left_out = len(tests) - len(kept) - len(tri)
    return dict(
        Sigm1=sigm1, Taum1=taum1, rows=len(kept) + len(tri), paths=len(tri), left_out=left_out
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", nargs="?", type=Path, default=SOURCE)
    parser.add_argument("output", nargs="?", type=Path, default=OUTPUT)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    for k, v in build(args.source, args.output).items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
