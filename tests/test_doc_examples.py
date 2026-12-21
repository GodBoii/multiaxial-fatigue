"""Execute the self-contained Python examples opted in by the user docs."""

from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SMOKE_EXAMPLES = re.compile(r"^<!-- smoke-test -->\n```python\n(.*?)^```[ \t]*$", re.M | re.S)


@pytest.mark.parametrize("doc", ["user-guide.md", "fe-csv-format.md"])
def test_documented_python_examples(doc, tmp_path):
    if doc == "fe-csv-format.md":
        pytest.importorskip("h5py")
        source = Path("docs/examples/fe-csv/tube_two_steps.csv")
        (tmp_path / source).parent.mkdir(parents=True)
        shutil.copyfile(ROOT / source, tmp_path / source)

    examples = SMOKE_EXAMPLES.findall((ROOT / "docs" / doc).read_text(encoding="utf-8"))
    assert examples, f"{doc}: no Python examples opted into the smoke test"
    for i, example in enumerate(examples, start=1):
        script = tmp_path / f"example-{i}.py"
        script.write_text(example, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30
        )
        assert result.returncode == 0, f"{doc}, example {i}:\n{result.stdout}{result.stderr}"
