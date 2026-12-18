"""Build the life workbook 25_Al7075_T651_Karolczuk from Karolczuk, Kluger & Palin-Luc (2021).

Source: Karolczuk A, Kluger K, Palin-Luc T. Fatigue failure probability estimation of the
7075-T651 aluminum alloy under multiaxial loading based on the life-dependent material
parameters concept. Int J Fatigue 2021;147:106174, doi:10.1016/j.ijfatigue.2021.106174. Tables 1
and 2 are transcribed in Experimental_Data/sources/Karolczuk2021/al7075_t651_table1.csv; this
script turns that transcription into the multifat workbook.

Scope (decision d145): 7075-T651 extruded bar, smooth hourglass specimens (gauge diameter 9-11 mm,
Kt 1.04 in bending and 1.02 in torsion), fully reversed sinusoidal loading, 82 tests:

  - plane bending (21, of which 2 run-outs), torsion (21, of which 2 run-outs), and in-phase
    bending-torsion at tau_a/sigma_a = 1.02 (20) and 0.50 (20);
  - nominal stress amplitudes as printed (Kt not applied); the bending stress enters the axial
    column with "derived from" = BENDING (stress gradient not modelled, as d122);
  - life = 20 % stiffness drop.
  - Summary: Sy, Su, E of Section 2.1; nu = 0.33 (not given by the paper; declared value, as d144).
    Sigm1 and Taum1 are the authors' Kohout-Vechet curves of Table 2 at 1e6 cycles (repository
    choice, d142: the paper gives no fatigue limits; the authors' own fit is used).

Usage: uv run python tools/build_karolczuk_al7075.py [transcription.csv] [output.xlsx]
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Experimental_Data" / "sources" / "Karolczuk2021" / "al7075_t651_table1.csv"
OUTPUT = ROOT / "Experimental_Data" / "25_Al7075_T651_Karolczuk.xlsx"
DOI = "10.1016/j.ijfatigue.2021.106174"
AUTHORS = "Karolczuk A, Kluger K, Palin-Luc T."
YEAR = 2021
MATERIAL = "Al7075_T651_Karolczuk"
N_REF = 1e6  # reference life of Sigm1 and Taum1 (d142)
NU = 0.33  # Poisson ratio: not in the paper; declared repository value (as d144)

SUMMARY_HEADERS = [
    "Article DOI / Reference", "Authors", "Article year", "Material name",
    "Young's modulus (MPa)", "Poisson's ratio (-)", "Tensile strength (MPa)",
    "Yield strength (MPa)", "Tensile fatigue limit (MPa)", "Torsional fatigue limit (MPa)",
    "Number of Cycles (cycles)", "Stress ratio R", "Axial fatigue limit loading",
]  # fmt: skip
DATASET_HEADERS = [
    "Authors", "Article year", "Article DOI / Reference", "Specimen name",
    "Number of cycles to failure", "Run out (Yes/No)", "Failure type (complete rupture/stiffness decrease)",
    "Geometry type (flat/cylindrical/hollow cylinder)", "Notched", "Diameter (mm)",
    "Phase RADIAL load (°)", "Phase AXIAL load (°)", "Phase TORSIONAL load (°)",
    "Mean RADIAL stress  (MPa)", "Amplitute RADIAL stress  (MPa)",
    "Mean AXIAL stress  (MPa)", "Amplitute AXIAL stress  (MPa)", "derived from (AXIAL/BENDING) load",
    "Mean SHEAR stress  (MPa)", "Amplitute SHEAR stress  (MPa)",
    "Observation type (failure/run-out/fatigue limit)",
]  # fmt: skip


def read_transcription(path: Path = SOURCE) -> tuple[dict, dict, list[dict]]:
    """Properties (Section 2.1), Kohout-Vechet curves (Table 2) and tests (Table 1)."""
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith("#")))
    props = {r["quantity"]: float(r["value"]) for r in rows if r["kind"] == "property"}
    curves: dict = {}
    for r in (r for r in rows if r["kind"] == "curve"):
        curves.setdefault(r["series"], {})[r["quantity"]] = float(r["value"])
    tests = [
        dict(
            series=r["series"],
            sa=float(r["sigma_a_MPa"]),
            ta=float(r["tau_a_MPa"]),
            N=float(r["N_cycles"]),
            runout=r["runout"] == "yes",
        )
        for r in rows
        if r["kind"] == "test"
    ]
    return props, curves, tests


def kohout_vechet(curve: dict, n_cycles: float) -> float:
    """Eq. (5): S_f = beta1 (beta4 (N + beta3) / (N + beta4))^beta2."""
    b1, b2, b3, b4 = (curve[k] for k in ("beta1_MPa", "beta2", "beta3", "beta4"))
    return b1 * (b4 * (n_cycles + b3) / (n_cycles + b4)) ** b2


def build(source: Path = SOURCE, output: Path = OUTPUT) -> dict:
    props, curves, tests = read_transcription(source)
    sigm1 = round(kohout_vechet(curves["bending"], N_REF), 1)
    taum1 = round(kohout_vechet(curves["torsion"], N_REF), 1)

    out = openpyxl.Workbook()
    summary = out.active
    summary.title = "Summary"
    summary.append(SUMMARY_HEADERS)
    values = [props["E_MPa"], NU, props["Su_MPa"], props["Sy_MPa"], sigm1, taum1]
    summary.append([f"doi:{DOI}", AUTHORS, YEAR, MATERIAL, *values, N_REF, -1, "plane bending"])
    summary.append([None] * 3 + ["Average", *values, N_REF, -1, "plane bending"])
    ds = out.create_sheet("Dataset")
    ds.append(DATASET_HEADERS)
    count: dict[str, int] = {}
    for t in tests:
        count[t["series"]] = count.get(t["series"], 0) + 1
        name = f"{t['series'].replace(' ', '_').replace('.', 'p').upper()}_{count[t['series']]}"
        bending, shear = t["sa"] != 0.0, t["ta"] != 0.0
        ds.append([
            AUTHORS, YEAR, f"doi:{DOI}", name, t["N"], "Yes" if t["runout"] else "No",
            "stiffness decrease", "cylindrical", "No", "Null",
            "Null", 0 if bending else "Null", 0 if shear else "Null",
            0, 0, 0, t["sa"], "BENDING", 0, t["ta"],
            "run-out" if t["runout"] else "failure",
        ])  # fmt: skip
    out.save(output)
    return dict(Sigm1=sigm1, Taum1=taum1, rows=len(tests), runouts=sum(t["runout"] for t in tests))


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
