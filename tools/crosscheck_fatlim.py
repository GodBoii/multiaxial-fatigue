"""Match the limit states of the fatigue-limit workbooks with the FatLim load cases.

The 286 FatLim load cases of Papuga et al. (2018), doi:10.1111/ffe.12822, are in
``tests/data/papers/cizova2021_fatlim.csv`` (redistributed with the permission of J. Papuga). They
carry no FatLim item IDs or subset names, so each workbook limit state is matched by its loads:
amplitude and mean of the axial, hoop, radial and torsional channels within ``--tol-mpa`` and the
phase of each loaded channel against the axial one within ``--tol-deg`` (sign of the phase free,
the two conventions differ). The workbooks are read with their overlays.

Usage::

    uv run python tools/crosscheck_fatlim.py [--tol-mpa 1.0] [--tol-deg 1.5]

prints, for every fatigue-limit workbook, the matched FatLim rows, the R = -1 limits FatLim gives
for them and the workbook rows without a FatLim counterpart.
"""

from __future__ import annotations

import argparse
import csv
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
FATLIM = REPO / "tests" / "data" / "papers" / "cizova2021_fatlim.csv"
# channel: (FatLim column prefix, FatLim phase column, workbook tensor index)
CHANNELS = {
    "axial": ("sx", None, (1, 1)),
    "hoop": ("sy", "d_sy", (0, 0)),
    "radial": ("sz", "d_sz", (2, 2)),
    "torsion": ("txy", "d_txy", (0, 1)),
}


def fatlim_rows(path: Path = FATLIM) -> list[dict]:
    with open(path, encoding="utf-8") as handle:
        return list(csv.DictReader(line for line in handle if not line.startswith("#")))


def fatlim_case(row: dict) -> dict:
    """Channel -> (amplitude, mean, phase lag behind the axial channel in deg) of a FatLim row."""
    out = {}
    for name, (prefix, phase, _) in CHANNELS.items():
        a, m = float(row[f"{prefix}_a"]), float(row[f"{prefix}_m"])
        d = float(row[phase]) % 360.0 if phase and a > 1e-9 else 0.0
        out[name] = (a, m, d)
    return out


def workbook_case(case: dict) -> dict:
    """The same description of a workbook limit state from its harmonic stress tensors."""
    h = case["harmonics"]
    axial = complex(h["S_sin"][1, 1], h["S_cos"][1, 1])
    out = {}
    for name, (_, _, (i, j)) in CHANNELS.items():
        z = complex(h["S_sin"][i, j], h["S_cos"][i, j])
        a, m = abs(z), float(h["S_mean"][i, j])
        d = (
            float(np.degrees(np.angle(axial / z))) % 360.0
            if a > 1e-9 and abs(axial) > 1e-9
            else 0.0
        )
        out[name] = (a, m, d)
    return out


def same_loads(a: dict, b: dict, tol_mpa: float = 1.0, tol_deg: float = 1.5) -> bool:
    for name in CHANNELS:
        (aa, am, ad), (ba, bm, bd) = a[name], b[name]
        if abs(aa - ba) > tol_mpa or abs(am - bm) > tol_mpa:
            return False
        if aa > 1e-6:
            gap = min(abs(ad - bd) % 360.0, 360.0 - abs(ad - bd) % 360.0)
            mirror = min(abs(ad + bd) % 360.0, 360.0 - abs(ad + bd) % 360.0)
            if min(gap, mirror) > tol_deg:
                return False
    return True


def match(block: dict, rows: list[dict], tol_mpa: float, tol_deg: float) -> dict:
    """FatLim rows matched one-to-one by the limit states of a workbook block."""
    cases = [(int(r["row"]), fatlim_case(r), r) for r in rows]
    used, matched, unmatched = set(), [], []
    for case in block["runouts"].values():
        mine = workbook_case(case)
        hit = next(
            (k for k, (_, theirs, _) in enumerate(cases) if k not in used and same_loads(mine, theirs, tol_mpa, tol_deg)),
            None,
        )  # fmt: skip
        if hit is None:
            unmatched.append(case["meta"].get("excel_row"))
        else:
            used.add(hit)
            matched.append((case["meta"].get("excel_row"), cases[hit][0]))
    limits = sorted({(float(cases[k][2]["f_m1"]), float(cases[k][2]["t_m1"])) for k in used})
    return {"matched": matched, "unmatched": unmatched, "fatlim_limits": limits}


def main(argv=None) -> int:
    from multifat.imp.experimental_data import load_material_workbook

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tol-mpa", type=float, default=1.0)
    parser.add_argument("--tol-deg", type=float, default=1.5)
    args = parser.parse_args(argv)
    warnings.filterwarnings("ignore")
    rows = fatlim_rows()
    for path in sorted((REPO / "Experimental_Data").glob("*.xlsx")):
        block = next(iter(load_material_workbook(path).values()))
        if block["cases"] or not block["runouts"]:
            continue  # fatigue-limit workbooks only
        result = match(block, rows, args.tol_mpa, args.tol_deg)
        props = block["material"]
        print(
            f"{path.stem}: {len(block['runouts'])} limit states, {len(result['matched'])} matched "
            f"(FatLim rows {sorted(r for _, r in result['matched'])}); workbook limits "
            f"{props.get('Tensile_fatigue_limit_MPa')}/{props.get('Torsional_fatigue_limit_MPa')}, "
            f"FatLim limits {result['fatlim_limits']}; unmatched workbook rows {result['unmatched']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
