"""Split the three 34Cr4 batches of 5_34Cr4.xlsx into their own workbooks (decision d129).

The supplied workbook ``Experimental_Data/5_34Cr4.xlsx`` mixes three sources, each with its own
static strength and fatigue limits (Summary rows 2-4), and every criterion was calibrated on
their average (439 / 290 MPa), which belongs to none of them:

  - Heidenreich, Richter, Zenner, Konstruktion 36 (1984) 99-104: Rm 795 MPa, Dataset rows 2-21;
  - Zenner, Heidenreich, Richter, Z. Werkstofftech. 14 (1983) 406-417: Rm 858 MPa, rows 22-27;
  - Heidenreich, FKM-Forschungsheft 105 (1983): Rm 710 MPa, rows 28-42.

As for 42CrMo4_Reis (d055), each batch becomes one dataset. The supplied workbook is not
edited: its overlay (``src/multifat/imp/overlay_files/5_34Cr4.overlay.json``) keeps the 1984
batch, and this script writes the two others as derived workbooks, values only (formula cells
take their cached values):

  - ``21_34Cr4_Zenner1983.xlsx``: Summary row 3 and Dataset rows 22-27;
  - ``22_34Cr4_FKM105.xlsx``: Summary row 4 and Dataset rows 28-42, with the lives
    1500000 ... 1500014 (an autofill artefact of the compiled workbook: every row is a fatigue
    limit at 1.5e6 cycles) set to 1500000.

In each derived workbook the other Summary source rows are cleared and the Average row takes
the values of the kept source row (standard deviation 0); a Poisson ratio given as Null is set to
0.3, the steel value of decision d059 (the supplied average already used 0.3). The original sources are not
available to the repository; the values are those of the compiled workbook.

Usage: uv run python tools/split_34cr4.py [--source FILE] [--out-dir DIR]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Experimental_Data" / "5_34Cr4.xlsx"
SUMMARY_SOURCE_ROWS = (2, 3, 4)
AVERAGE_ROW, SD_ROW = 7, 8
NUMERIC_COLUMNS = "EFGHIJM"  # E, nu, Rm, Rp0.2, Sigm1, Taum1, K
BATCHES = {
    "21_34Cr4_Zenner1983.xlsx": {"summary_row": 3, "rows": range(22, 28), "life": None},
    "22_34Cr4_FKM105.xlsx": {"summary_row": 4, "rows": range(28, 43), "life": 1500000},
}


def _clear_row(ws, row: int) -> None:
    for col in range(1, ws.max_column + 1):
        ws.cell(row, col).value = None


def build(name: str, spec: dict, source: Path = SOURCE, out_dir: Path | None = None) -> Path:
    """Write the derived workbook of one batch and return its path."""
    wb = openpyxl.load_workbook(source, data_only=True)
    summary, dataset = wb["Summary"], wb["Dataset"]
    keep = spec["summary_row"]
    for row in SUMMARY_SOURCE_ROWS:
        if row != keep:
            _clear_row(summary, row)
    if summary[f"F{keep}"].value in (None, "Null"):
        summary[f"F{keep}"].value = 0.3  # d059: steel Poisson ratio when the source gives none
    for col in NUMERIC_COLUMNS:
        value = summary[f"{col}{keep}"].value
        summary[f"{col}{AVERAGE_ROW}"].value = value
        summary[f"{col}{SD_ROW}"].value = 0 if isinstance(value, (int, float)) else value
    life_col = [c.value for c in dataset[1]].index("Number of cycles to failure") + 1
    for row in range(2, dataset.max_row + 1):
        if row not in spec["rows"]:
            _clear_row(dataset, row)
        elif spec["life"] is not None:
            dataset.cell(row, life_col).value = spec["life"]
    path = (out_dir or source.parent) / name
    wb.save(path)
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", type=Path, default=SOURCE, help="supplied 34Cr4 workbook")
    parser.add_argument("--out-dir", type=Path, default=None, help="default: next to the source")
    return parser


def main(argv=None) -> None:
    args = build_parser().parse_args(argv)
    for name, spec in BATCHES.items():
        print(build(name, spec, source=args.source, out_dir=args.out_dir))


if __name__ == "__main__":
    main()
