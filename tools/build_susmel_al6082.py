"""Build the life workbook 24_Al6082_T6_Susmel from Susmel & Petrone (2003).

Source: Susmel L, Petrone N. Multiaxial fatigue life estimations for 6082-T6 cylindrical specimens
under in-phase and out-of-phase biaxial loadings. In: Biaxial/Multiaxial Fatigue and Fracture,
ESIS Publication 31, Elsevier 2003, pp. 83-104, doi:10.1016/S1566-1369(03)80006-7. Tables 2-5
and Fig. 13 are transcribed in Experimental_Data/sources/Susmel2003/al6082_t6_tables.csv; this
script turns that transcription into the multifat workbook.

Scope (decision d144): 6082-T6 extruded bar, solid polished specimens (d = 20 mm), fully reversed
plane bending and torsion at 4 Hz, 44 tests, all failures (2 % stiffness drop):

  - Tables 4-5 (28 bending-torsion tests): the measured values as printed (amplitudes, the small
    means and the measured phase delta of the shear against the bending stress).
  - Tables 2-3 (8 bending and 8 torsion tests, the calibration tests): nominal fully reversed
    loading, the printed amplitude of the nominal channel only; the printed small means and the
    parasitic cross component (3-5 MPa shear in bending, 13-24 MPa bending in torsion) are set
    to zero so that they form the R = -1 design sets (repository choice, maintainer). The
    authors' own fit (Fig. 13) uses the measured stresses; on the nominal stresses it moves by at
    most 0.5 % (tests/test_susmel_dataset.py).
  - The bending stress is the nominal surface amplitude, entered in the axial column with
    "derived from" = BENDING (stress gradient not modelled, as d122).
  - Summary: Su, Sy, E of p. 88; nu = 0.33 (not given by the paper; declared repository value,
    maintainer, d144). Sigm1 = 2 tau_A,Ref(rho = 1) =
    133.0 MPa (plane bending) and Taum1 = tau_A,Ref(rho = 0) = 76.8 MPa, the authors' Woehler
    curves of Fig. 13 at N_Ref = 2e6 cycles (repository choice: the paper gives no fatigue limits).
  - Waveform: not stated; the crossplots of Fig. 6 (a line and an ellipse) are those of sinusoidal
    signals, so one harmonic per channel is used.

Usage: uv run python tools/build_susmel_al6082.py [transcription.csv] [output.xlsx]
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Experimental_Data" / "sources" / "Susmel2003" / "al6082_t6_tables.csv"
OUTPUT = ROOT / "Experimental_Data" / "24_Al6082_T6_Susmel.xlsx"
DOI = "10.1016/S1566-1369(03)80006-7"
AUTHORS = "Susmel L, Petrone N."
YEAR = 2003
MATERIAL = "Al6082_T6_Susmel"
NOMINAL_TABLES = {"2": "bending", "3": "torsion"}  # calibration tests, nominal loading (d144)
NU = 0.33  # Poisson ratio: not in the paper; declared repository value (maintainer, d144)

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
    """Properties (p. 88), Woehler curves (Fig. 13) and tests (Tables 2-5) as printed."""
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith("#")))
    props = {r["quantity"]: float(r["value"]) for r in rows if r["kind"] == "property"}
    curves: dict = {}
    for r in (r for r in rows if r["kind"] == "curve"):
        curves.setdefault(r["specimen"] or "common", {})[r["quantity"]] = float(r["value"])
    tests = [
        dict(
            specimen=r["specimen"],
            table=r["table"],
            sa=float(r["sigma_x_a_MPa"]),
            sm=float(r["sigma_x_m_MPa"]),
            ta=float(r["tau_xy_a_MPa"]),
            tm=float(r["tau_xy_m_MPa"]),
            delta=float(r["delta_deg"]),
            lam=float(r["lambda"]),
            N=float(r["N_cycles"]),
        )
        for r in rows
        if r["kind"] == "test"
    ]
    return props, curves, tests


def workbook_loads(test: dict) -> dict:
    """Stresses entered in the workbook: nominal for Tables 2-3, as printed for Tables 4-5."""
    nominal = NOMINAL_TABLES.get(test["table"])
    if nominal == "bending":
        return dict(sa=test["sa"], sm=0.0, ta=0.0, tm=0.0, delta=0.0)
    if nominal == "torsion":
        return dict(sa=0.0, sm=0.0, ta=test["ta"], tm=0.0, delta=0.0)
    return {k: test[k] for k in ("sa", "sm", "ta", "tm", "delta")}


def build(source: Path = SOURCE, output: Path = OUTPUT) -> dict:
    props, curves, tests = read_transcription(source)
    sigm1 = round(2.0 * curves["bending"]["tau_A_Ref_MPa"], 1)
    taum1 = curves["torsion"]["tau_A_Ref_MPa"]
    n_ref = curves["common"]["N_Ref"]

    out = openpyxl.Workbook()
    summary = out.active
    summary.title = "Summary"
    summary.append(SUMMARY_HEADERS)
    values = [props["E_MPa"], NU, props["Su_MPa"], props["Sy_MPa"], sigm1, taum1]
    summary.append([f"doi:{DOI}", AUTHORS, YEAR, MATERIAL, *values, n_ref, -1, "plane bending"])
    summary.append([None] * 3 + ["Average", *values, n_ref, -1, "plane bending"])
    ds = out.create_sheet("Dataset")
    ds.append(DATASET_HEADERS)
    for t in tests:
        loads = workbook_loads(t)
        bending = loads["sa"] != 0.0 or loads["sm"] != 0.0
        shear = loads["ta"] != 0.0 or loads["tm"] != 0.0
        ds.append([
            AUTHORS, YEAR, f"doi:{DOI}", t["specimen"], t["N"], "No",
            "stiffness decrease", "cylindrical", "No", props["diameter_mm"],
            "Null", 0 if bending else "Null", loads["delta"] if shear else "Null",
            0, 0, loads["sm"], loads["sa"], "BENDING", loads["tm"], loads["ta"], "failure",
        ])  # fmt: skip
    out.save(output)
    return dict(Sigm1=sigm1, Taum1=taum1, N_ref=n_ref, rows=len(tests))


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
