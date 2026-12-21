"""Build the workbook 27_AISI316L_Braun from the Braun rows of the supplied 8_AISI316L.

Source: Braun M, et al. Materials & Design 244 (2024) 113122, doi:10.1016/j.matdes.2024.113122.
The supplied workbook ``8_AISI316L.xlsx`` (SHA-256 below) holds 59 Braun et al. rows: 17 plain
specimens of the wrought (hot-rolled and annealed) sheet, digitised from Fig. 13(i), and 42 V- and
U-notched wrought specimens, which Tables 5-6 of the paper print. This script takes the plain rows
as supplied; it does not re-read the figure.

Scope (maintainer decision d160, 21 December 2026, issue #24): Janssens' SA-312 316L tubes and
Braun's hot-rolled 316L sheet are different batches (author rule d101), so the Braun rows leave
``8_AISI316L`` (by its overlay, ``drop_case``). Only the base material in plain specimens is
kept (maintainer, 21 December 2026): the paper's PBF-LB/M and WAAM specimens were never imported,
and the notched rows, out of the scope of the plain-specimen criteria, are left out. The workbook:

  - Summary: the Braun source row as supplied, except E and nu, which are Null (d056: the
    printed 219 GPa / 0.29 are X-ray elastic constants of the (220) planes for residual stresses,
    not bulk values) and the reference cell, which keeps the DOI only (the supplied cell also
    holds a pasted Delahay title). The tensile fatigue limit 387.8 MPa at R = 0 and 1e6 cycles
    is the stress range Delta sigma_R,50% of Fig. 13(i), which at R = 0 equals the maximum
    stress; the importer reads R = -1 limits only, so it is information. The Material class
    (steel) is set by the overlay, as for every workbook (d147);
  - Dataset: the 17 plain rows (14 failures, 3 run-outs; R = 0, 8 Hz, sigma_a = sigma_m =
    Delta sigma_nom / 2, round specimens d = 4 mm, Fig. 2) with every column as cached in the
    supplied file (formula results stored as values), including the restored mean stresses (d061).
    Check against the paper: the Basquin fit of the 13 failures below 1e6 cycles (the paper leaves
    out failures between 1e6 and 2e6) gives Delta sigma_R,50% = 384.6 MPa and k = 7.84, against
    387.8 MPa and 8.33 printed in Fig. 13(i) (digitisation).

Usage: uv run python tools/build_braun_aisi316l.py [supplied.xlsx] [output.xlsx]
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SUPPLIED = ROOT / "Experimental_Data" / "8_AISI316L.xlsx"
SUPPLIED_SHA256 = "f822e4c39deb6bacb26c2019bda4744ebaf4c7a327c808ccfc19c9b7358821ee"
OUTPUT = ROOT / "Experimental_Data" / "27_AISI316L_Braun.xlsx"
AUTHORS = "Braun et al."
DOI = "10.1016/j.matdes.2024.113122"
SUMMARY_ROW = 3  # the Braun source row of the supplied Summary
N_ROWS = 17  # plain Braun rows of the supplied Dataset (14 failures, 3 run-outs)


def braun_rows(ws) -> list[int]:
    """Dataset row numbers of the plain Braun tests (base material, no notch)."""
    notched = [c for c in range(1, ws.max_column + 1) if ws.cell(1, c).value == "Notched"][0]
    return [
        r
        for r in range(2, ws.max_row + 1)
        if ws.cell(r, 1).value == AUTHORS and ws.cell(r, notched).value == "No"
    ]


def build(supplied: Path = SUPPLIED, output: Path = OUTPUT) -> Path:
    """Write the Braun workbook from the supplied file and return its path."""
    digest = hashlib.sha256(supplied.read_bytes()).hexdigest()
    if digest != SUPPLIED_SHA256:
        raise SystemExit(f"{supplied.name}: SHA-256 {digest} is not the supplied file")
    src = openpyxl.load_workbook(supplied, data_only=True)

    out = openpyxl.Workbook()
    summary = out.active
    summary.title = "Summary"
    s_src = src["Summary"]
    headers = [s_src.cell(1, c).value for c in range(1, s_src.max_column + 1)]
    headers = [h for h in headers if h is not None]
    summary.append(headers)
    row = {h: s_src.cell(SUMMARY_ROW, i + 1).value for i, h in enumerate(headers)}
    if row["Authors"] != AUTHORS:
        raise SystemExit(f"Summary row {SUMMARY_ROW} is {row['Authors']!r}, expected {AUTHORS}")
    row["Article DOI / Reference"] = DOI  # the supplied cell also holds a pasted Delahay title
    row["Young's modulus (MPa)"] = "Null"  # d056: X-ray elastic constants, not bulk values
    row["Poisson's ratio (-)"] = "Null"
    row["K"] = "Null"  # no torsional limit
    summary.append([row[h] for h in headers])
    # one source row: the material values (Average row, as in the supplied layout) are its values
    first = headers.index("Young's modulus (MPa)")
    summary.append(["Average", None, None, None, *[row[h] for h in headers[first:]]])

    dataset = out.create_sheet("Dataset")
    d_src = src["Dataset"]
    columns = range(1, d_src.max_column + 1)
    dataset.append([d_src.cell(1, c).value for c in columns])
    rows = braun_rows(d_src)
    if len(rows) != N_ROWS:
        raise SystemExit(f"found {len(rows)} Braun rows, expected {N_ROWS}")
    for r in rows:
        dataset.append([d_src.cell(r, c).value for c in columns])

    output.parent.mkdir(parents=True, exist_ok=True)
    out.save(output)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("supplied", nargs="?", type=Path, default=SUPPLIED)
    parser.add_argument("output", nargs="?", type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(build(args.supplied, args.output))


if __name__ == "__main__":
    main()
