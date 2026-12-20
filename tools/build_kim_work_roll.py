"""Build the life workbook 26_Cr5_WorkRoll_Kim from Kim, Nam, Kwak & Hwang (2004).

Source: Kim KS, Nam KM, Kwak GJ, Hwang SM. A fatigue life model for 5% chrome work roll steel
under multiaxial loading. Int J Fatigue 2004;26(7):683-689, doi:10.1016/j.ijfatigue.2003.11.005.
Section 2 and Tables 2-4 are transcribed in
Experimental_Data/sources/Kim2004/work_roll_steel_tables.csv; this script turns that
transcription into the multifat workbook.

Scope (decision d153, after d142 and d151): 5 % Cr work roll steel, solid round specimens
(gauge diameter 6 mm), load control with triangular waveforms (Section 3), 42 tests, all failed:

  - every test is a closed polygonal path in the Paths sheet. A triangular wave reaches its
    extrema at its peaks and is linear in between, so one period of a test is the polygon through
    the peaks of both channels:
        sigma(t) = sigma_m + sigma_a w(t),  tau(t) = tau_a w(t - phi/360),
    with w the unit triangle wave (period 1, w = 1 at t = 1/4, -1 at t = 3/4) and phi the
    measured phase of Table 3. The uniaxial and torsion tests (Table 2) are segments, which the
    importer stores as the sinusoid between the same end points (d151); the combined tests at
    measured phases 7-108 deg are convex parallelograms, kept as polygons. Whether the shear
    leads or lags does not change the path (its mirror in time), so the sign of phi is immaterial;
  - Summary: E, Sy, Su of Section 2; nu = 0.3 (not given by the paper; declared value, maintainer
    decision of 19 December 2026); the Material class (steel) is set by the workbook's overlay,
    as for every workbook (d147). Sigm1 and Taum1 are the repository's
    Basquin fits (amplitude = coef (2N)^exp) of the fully reversed axial series U1 and torsion
    series T of Table 2, evaluated at 1e6 cycles (d142; torsion interpolated, axial
    extrapolated about one decade).

Usage: uv run python tools/build_kim_work_roll.py [transcription.csv] [output.xlsx]
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from multifat.eval.material_fits import fit_basquin  # noqa: E402

SOURCE = ROOT / "Experimental_Data" / "sources" / "Kim2004" / "work_roll_steel_tables.csv"
OUTPUT = ROOT / "Experimental_Data" / "26_Cr5_WorkRoll_Kim.xlsx"
DOI = "10.1016/j.ijfatigue.2003.11.005"
AUTHORS = "Kim KS, Nam KM, Kwak GJ, Hwang SM."
YEAR = 2004
MATERIAL = "Cr5_WorkRoll_Kim"
N_REF = 1e6  # reference life of Sigm1 and Taum1 (d142)
NU = 0.3  # Poisson ratio: not in the paper; declared repository value (d153)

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
    "Observation type (failure/run-out/fatigue limit)", "Path",
]  # fmt: skip
PATH_HEADERS = ["Path", "Vertex", "Radial (MPa)", "Axial (MPa)", "Shear (MPa)"]


def read_transcription(path: Path = SOURCE) -> tuple[dict[str, float], list[dict]]:
    """Material properties (Section 2) and tests (Tables 2-4) of the transcription."""
    with open(path, encoding="utf-8") as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith("#")))
    props = {r["quantity"]: float(r["value"]) for r in rows if r["kind"] == "property"}
    tests = [
        dict(
            name=r["specimen"],
            loading=r["loading"],
            sa=float(r["sigma_a_MPa"]),
            sm=float(r["sigma_m_MPa"]),
            ta=float(r["tau_a_MPa"]),
            phase=float(r["phase_deg"]) if r["phase_deg"] else 0.0,
            N=float(r["N_cycles"]),
        )
        for r in rows
        if r["kind"] == "test"
    ]
    return props, tests


def triangle(t: np.ndarray) -> np.ndarray:
    """Unit triangle wave of period 1: 0 at t = 0, 1 at 1/4, 0 at 1/2, -1 at 3/4."""
    u = np.mod(np.asarray(t, dtype=float) + 0.25, 1.0)
    return np.where(u < 0.5, 4.0 * u - 1.0, 3.0 - 4.0 * u)


def path_vertices(sa: float, sm: float, ta: float, phase_deg: float) -> list[tuple[float, float]]:
    """(axial, shear) at the peaks of both channels over one period, in time order.

    Between consecutive peaks both channels are linear in time, so these points are the vertices
    of the closed path; channels without amplitude contribute no peaks.
    """
    shift = phase_deg / 360.0
    times = set()
    if sa:
        times |= {0.25, 0.75}
    if ta:
        times |= {round((0.25 + shift) % 1.0, 12), round((0.75 + shift) % 1.0, 12)}
    t = np.array(sorted(times))
    axial = sm + sa * triangle(t)
    shear = ta * triangle(t - shift)
    return [(float(a), float(s)) for a, s in zip(axial, shear)]


def basquin_strengths(tests: list[dict], n_ref: float = N_REF) -> tuple[float, float, dict]:
    """Repository Basquin fits of the U1 axial and T torsion series (R = -1) at ``n_ref``."""
    axial = [t for t in tests if t["loading"] == "uniaxial" and t["sm"] == 0.0]
    torsion = [t for t in tests if t["loading"] == "torsion"]
    fits = {
        "axial": fit_basquin([t["sa"] for t in axial], [t["N"] for t in axial]),
        "torsion": fit_basquin([t["ta"] for t in torsion], [t["N"] for t in torsion]),
    }
    sigm1, taum1 = (fits[k]["coef"] * (2.0 * n_ref) ** fits[k]["exp"] for k in ("axial", "torsion"))
    return sigm1, taum1, fits


def build(source: Path = SOURCE, output: Path = OUTPUT) -> dict:
    props, tests = read_transcription(source)
    sigm1, taum1, _ = basquin_strengths(tests)
    sigm1, taum1 = round(sigm1, 1), round(taum1, 1)

    out = openpyxl.Workbook()
    summary = out.active
    summary.title = "Summary"
    summary.append(SUMMARY_HEADERS)
    values = [props["E_MPa"], NU, props["Su_MPa"], props["Sy_MPa"], sigm1, taum1]
    tail = [N_REF, -1, "push-pull"]
    summary.append([f"doi:{DOI}", AUTHORS, YEAR, MATERIAL, *values, *tail])
    summary.append([None] * 3 + ["Average", *values, *tail])
    ds = out.create_sheet("Dataset")
    ds.append(DATASET_HEADERS)
    ps = out.create_sheet("Paths")
    ps.append(PATH_HEADERS)
    for t in tests:
        verts = path_vertices(t["sa"], t["sm"], t["ta"], t["phase"])
        for k, (axial, shear) in enumerate(verts, start=1):
            ps.append([t["name"], k, 0.0, axial, shear])
        axial_on, shear_on = t["sa"] != 0.0 or t["sm"] != 0.0, t["ta"] != 0.0
        ds.append([
            AUTHORS, YEAR, f"doi:{DOI}", t["name"], t["N"], "No", "complete rupture",
            "cylindrical", "No", props["diameter_mm"],
            "Null", 0 if axial_on else "Null", t["phase"] if shear_on else "Null",
            0, 0, t["sm"], t["sa"], "AXIAL", 0, t["ta"], "failure", t["name"],
        ])  # fmt: skip
    out.save(output)
    return dict(Sigm1=sigm1, Taum1=taum1, rows=len(tests))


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
