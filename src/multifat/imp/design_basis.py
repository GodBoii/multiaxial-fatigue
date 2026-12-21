"""Tests behind constants supplied in a workbook Summary (decision d156, issue #14).

A fatigue limit or another constant of the Summary may come from tests of the same Dataset (for
example the authors' torsion curve fitted on the torsion tests). Those tests then informed the
constant every criterion uses, so they are reported as design rows (Flag = 0) for every method
and kept out of every assessed statistic, like the tests behind a fitted constant.

A declaration ``imp/design_basis/<workbook stem>.json`` lists, per constant, the specimen IDs of
those tests, the source and the decision. It names the workbook's dataset fingerprint, as an
overlay does, so a declaration that no longer matches its workbook stops the import.
"""

from __future__ import annotations

import json
from pathlib import Path

FOLDER = Path(__file__).with_name("design_basis")


class DesignBasisError(ValueError):
    """A design-basis declaration does not match its workbook."""


def declaration_path(workbook: str | Path) -> Path | None:
    path = FOLDER / f"{Path(workbook).stem}.json"
    return path if path.is_file() else None


def resolve_design_basis(workbook: str | Path, block: dict) -> dict[str, list[int]]:
    """{constant: [case ids]} of the declared tests of ``workbook`` (empty without a file)."""
    path = declaration_path(workbook)
    if path is None:
        return {}
    from multifat.report.subsets import dataset_fingerprint

    declaration = json.loads(path.read_text(encoding="utf-8"))
    found = dataset_fingerprint(block)
    if declaration.get("expected_fingerprint") != found:
        raise DesignBasisError(
            f"{path.name}: dataset fingerprint {found} differs from the declared "
            f"{declaration.get('expected_fingerprint')}; review the declaration for the new data"
        )
    by_specimen = {str(c["meta"].get("specimen_id")): int(k) for k, c in block["cases"].items()}
    out = {}
    for entry in declaration["constants"]:
        missing = [s for s in entry["specimens"] if s not in by_specimen]
        if missing:
            raise DesignBasisError(
                f"{path.name}: specimens {missing} are not failures of the workbook"
            )
        out[entry["constant"]] = sorted(by_specimen[s] for s in entry["specimens"])
    return out
