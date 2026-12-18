"""Compare the content of two sets of material workbooks (observations and Summary properties).

Used to cross-check an external copy of the dataset, e.g. the WG4.3 record on Zenodo
(doi:10.5281/zenodo.23083493), with ``Experimental_Data/``. A file-level hash cannot do this:
two xlsx files with the same cells differ in their bytes. Each workbook is read with the
repository importer, as supplied (no overlay) and, for the repository side, also with its
overlays; an observation is (failure or run-out, life, harmonic stress tensors rounded to 1e-3
MPa) and the Summary properties are E, nu, Sy, Su and the two R = -1 limits.

Usage::

    uv run python -I tools/compare_workbooks.py <external_dir> [--pair ours=theirs ...]

Without ``--pair`` the WG4.3 file names are used. The external files are read as data only.
"""

from __future__ import annotations

import argparse
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
WG43_PAIRS = {
    "10_En3B": "En3B", "11_GJS600": "GJS600", "12_GGG60": "GGG60", "13_S65A": "S65A",
    "1_Ti6Al4V_Meneghetti": "Ti6Al4V", "2_CX18": "CX18", "3_25CrMo4": "25CrMo4",
    "4_30NCD16": "30NCD16", "5_34Cr4": "34Cr4", "6_42CrMo4_Santus": "42CrMo4_QT",
    "7_982FA": "982FA", "8_AISI316L": "AISI316L",
}  # fmt: skip
PROPERTIES = (
    "E_MPa",
    "nu",
    "Yield_strength_MPa",
    "Tensile_strength_MPa",
    "Tensile_fatigue_limit_MPa",
    "Torsional_fatigue_limit_MPa",
)


def observations(block: dict) -> list[tuple]:
    """Sorted (kind, life, stress tensors) of every failure and run-out of a material block."""
    out = []
    for kind in ("cases", "runouts"):
        for case in (block.get(kind) or {}).values():
            h = case["harmonics"]
            tensors = np.concatenate([np.ravel(h[k]) for k in ("S_mean", "S_sin", "S_cos")])
            out.append(
                (kind, round(float(case["meta"]["Nf_cycles"]), 1), tuple(np.round(tensors, 3)))
            )
    return sorted(out)


def compare_blocks(ours: dict, theirs: dict) -> dict:
    """Counts of common and unmatched observations and the differing Summary properties."""
    a, b = observations(ours), observations(theirs)
    sa, sb = set(a), set(b)
    return {
        "n_ours": len(a),
        "n_theirs": len(b),
        "common": len(sa & sb),
        "only_ours": len(sa - sb),
        "only_theirs": len(sb - sa),
        "properties": {
            k: (ours["material"].get(k), theirs["material"].get(k))
            for k in PROPERTIES
            if ours["material"].get(k) != theirs["material"].get(k)
        },
    }


def _block(path: Path, overlay: bool) -> dict:
    from multifat.imp.experimental_data import load_material_workbook

    return next(iter(load_material_workbook(path, overlay=overlay).values()))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("external_dir", type=Path)
    parser.add_argument("--pair", action="append", default=[], help="ours=theirs (file stems)")
    args = parser.parse_args(argv)
    pairs = dict(p.split("=", 1) for p in args.pair) or WG43_PAIRS
    warnings.filterwarnings("ignore")
    for ours, theirs in pairs.items():
        external = _block(args.external_dir / f"{theirs}.xlsx", overlay=False)
        print(f"{ours} vs {theirs}")
        for overlay in (False, True):
            result = compare_blocks(
                _block(REPO / "Experimental_Data" / f"{ours}.xlsx", overlay), external
            )
            tag = "overlaid" if overlay else "supplied"
            print(f"  [{tag}] {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
