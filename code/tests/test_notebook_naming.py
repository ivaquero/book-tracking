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


@pytest.mark.parametrize(
    ("cells", "expected"),
    [
        (
            """\
@app.cell
def _(np):
    _ax = np.zeros(3)
    return (np,)
""",
            ["_ax"],
        ),
        (
            """\
@app.cell
def _(np):
    _xs = np.arange(3)
    return (_xs,)
""",
            ["_xs"],
        ),
        (
            """\
@app.cell
def _(_shared):
    print(_shared)
""",
            ["_shared"],
        ),
        (
            """\
@app.cell
def _(np):
    def _fx(x):
        return x

    return (np,)
""",
            ["_fx"],
        ),
    ],
)
def test_leading_underscore_variables_are_rejected(
    tmp_path: Path, cells: str, expected: list[str]
) -> None:
    path = _write_notebook(tmp_path, cells)

    _, violations = checker.analyze_notebook(path)

    assert [violation.name for violation in violations] == expected
    assert all(
        "must not start with '_'" in violation.reason for violation in violations
    )


def test_placeholder_and_dunder_names_are_allowed(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _(np):
    _, ax = np.subplots()
    values = [x for x in range(3)]
    for _ in range(2):
        values.append(1)
    first, _ = (1, 2)
    return (ax, values)
""",
    )

    _, violations = checker.analyze_notebook(path)

    assert violations == []


def test_attributes_and_keyword_names_are_not_variables(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _(obj):
    result = obj._helper(_flag=True)
    return (result,)
""",
    )

    _, violations = checker.analyze_notebook(path)

    assert violations == []


def test_trailing_underscore_is_allowed(tmp_path: Path) -> None:
    path = _write_notebook(
        tmp_path,
        """\
@app.cell
def _():
    range_ = 1
    return (range_,)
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
    value = 1
    return (value,)
""",
    )

    assert checker.main([str(good)]) == 0
    captured = capsys.readouterr()
    assert "Checked 1 notebook(s), 1 cell(s): OK" in captured.out
