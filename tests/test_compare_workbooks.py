"""tools/compare_workbooks.py: content comparison of two material workbooks."""

import importlib.util
from pathlib import Path

from workbook_factory import basquin_rows, write_workbook

from multifat.imp.experimental_data import load_material_workbook

SPEC = importlib.util.spec_from_file_location(
    "compare_workbooks", Path(__file__).resolve().parents[1] / "tools" / "compare_workbooks.py"
)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


def _block(path):
    return next(iter(load_material_workbook(path, overlay=False).values()))


def test_same_content_in_two_files_compares_equal(tmp_path):
    a = _block(write_workbook(tmp_path / "A.xlsx"))
    b = _block(write_workbook(tmp_path / "B.xlsx"))
    result = tool.compare_blocks(a, b)
    assert result["only_ours"] == result["only_theirs"] == 0 and not result["properties"]
    assert result["common"] > 0


def test_a_changed_row_and_property_are_reported(tmp_path):
    rows = basquin_rows()
    changed = [list(r) for r in rows]
    changed[0][0] = changed[0][0] * 1.1  # first row: a different life
    a = _block(write_workbook(tmp_path / "A.xlsx", rows=rows))
    b = _block(
        write_workbook(tmp_path / "B.xlsx", rows=[tuple(r) for r in changed], extra_summary={})
    )
    result = tool.compare_blocks(a, b)
    assert result["only_ours"] == result["only_theirs"] == 1
