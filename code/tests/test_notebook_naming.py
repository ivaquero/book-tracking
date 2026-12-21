"""Tests for the marimo notebook underscore-naming checker."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
CHECKER_PATH = REPO_ROOT / "scripts" / "check_notebooks.py"
NOTEBOOK_DIR = REPO_ROOT / "book" / "content"


def _load_checker() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_notebooks", CHECKER_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


checker = _load_checker()


def _write_notebook(directory: Path, cells: str) -> Path:
    path = directory / "demo.py"
    path.write_text(
        'import marimo\n\n__generated_with = "0.26.1"\napp = marimo.App()\n\n\n'
        + cells,
        encoding="utf-8",
    )
    return path


def test_project_notebooks_pass() -> None:
    cells, violations = checker.check_paths([NOTEBOOK_DIR])

    assert cells > 0
    assert violations == []


def test_exported_underscore_name_is_rejected(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _():
    import numpy as np

    return (np,)


@app.cell
def _(np):
    _xs = np.arange(3)
    return (_xs,)
""",
    )

    _, violations = checker.analyze_notebook(path)

    assert [(v.name, v.line) for v in violations] == [("_xs", 17)]
    assert "returned to other cells" in violations[0].reason


def test_underscore_cell_parameter_is_rejected(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _(_shared):
    print(_shared)
""",
    )

    _, violations = checker.analyze_notebook(path)

    assert [v.name for v in violations] == ["_shared"]
    assert "cell parameter" in violations[0].reason


def test_cross_cell_underscore_reference_is_rejected(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _(np):
    _z = np.arange(3)
    return (_z,)


@app.cell
def _(np):
    ys = _z + 1
    return (ys,)
""",
    )

    _, violations = checker.analyze_notebook(path)

    assert [(v.name, v.line) for v in violations] == [("_z", 10), ("_z", 15)]
    assert "returned to other cells" in violations[0].reason
    assert "referenced across cells" in violations[1].reason


def test_cell_local_underscore_names_are_allowed(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _(np):
    _tmp = np.arange(3)

    def _helper(values):
        return [v * 2 for v in values]

    zs = _helper(_tmp)
    return (zs,)


@app.cell
def _(zs):
    total = sum(zs)
    print(total)
""",
    )

    _, violations = checker.analyze_notebook(path)

    assert violations == []


def test_non_notebook_file_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "plain.py"
    path.write_text("x = 1\n", encoding="utf-8")

    with pytest.raises(ValueError, match="marimo notebook"):
        checker.analyze_notebook(path)


def test_main_reports_violations_on_stderr(tmp_path: Path, capsys) -> None:
    bad = _write_notebook(
        tmp_path,
        """\
@app.cell
def _():
    _hidden = 1
    return (_hidden,)
""",
    )

    assert checker.main([str(bad)]) == 1
    captured = capsys.readouterr()
    assert "_hidden" in captured.err
    assert "Notebook naming violations" in captured.err


def test_main_accepts_compliant_notebook(tmp_path: Path, capsys) -> None:
    good = _write_notebook(
        tmp_path,
        """\
@app.cell
def _():
    _scratch = 1
    value = _scratch + 1
    return (value,)
""",
    )

    assert checker.main([str(good)]) == 0
    captured = capsys.readouterr()
    assert "Checked 1 notebook(s), 1 cell(s): OK" in captured.out
