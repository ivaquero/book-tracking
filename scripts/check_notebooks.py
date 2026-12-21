#!/usr/bin/env python3
"""Enforce the variable-naming rule for the marimo notebooks.

Every variable in ``book/content/*.py`` is a non-private notebook variable and
must be named without a leading underscore (for example ``ax_1``, not ``_ax``),
including cell-local scratch variables defined inside a cell. Only the ``_``
placeholder (unused unpacked values and loop counters) and dunder names
(``__name__``, marimo's ``__generated_with``) are exempt; the cell function
name ``_`` is part of marimo's serialization format.

This checker parses ``book/content/*.py`` with the standard library only, so
it can run without installing the project environment:

    python scripts/check_notebooks.py
    python scripts/check_notebooks.py book/content/filters-bayes.py
"""

from __future__ import annotations

import argparse
import ast
import sys
from pathlib import Path
from typing import NamedTuple

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = REPO_ROOT / "book" / "content"
REASON = (
    "notebook variable names must not start with '_' "
    "(only '_' and dunder names are exempt)"
)


class Violation(NamedTuple):
    """One naming violation in a notebook."""

    path: Path
    line: int
    name: str
    reason: str


def _is_marimo_cell(node: ast.stmt) -> bool:
    """Return True for a top-level ``@app.cell``-decorated function."""
    if not isinstance(node, ast.FunctionDef):
        return False
    for decorator in node.decorator_list:
        func = decorator.func if isinstance(decorator, ast.Call) else decorator
        if (isinstance(func, ast.Attribute) and func.attr == "cell") or (
            isinstance(func, ast.Name) and func.id == "cell"
        ):
            return True
    return False


def _is_offending(name: str) -> bool:
    """Flag leading underscores while exempting ``_`` and dunder names."""
    if not name.startswith("_") or name == "_":
        return False
    return not (name.startswith("__") and name.endswith("__"))


class _CellNames(ast.NodeVisitor):
    """Collect offending variable names in a cell, in order of appearance.

    Attribute names (``obj._field``) and keyword argument names
    (``call(_flag=True)``) are not variables and are therefore ignored.
    """

    def __init__(self) -> None:
        self.names: dict[str, int] = {}

    def _add(self, name: str | None, line: int) -> None:
        if name is not None and _is_offending(name):
            self.names.setdefault(name, line)

    def visit_Name(self, node: ast.Name) -> None:
        self._add(node.id, node.lineno)

    def visit_arg(self, node: ast.arg) -> None:
        self._add(node.arg, node.lineno)
        self.generic_visit(node)

    def _visit_definition(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
    ) -> None:
        self._add(node.name, node.lineno)
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_definition(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_definition(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self._visit_definition(node)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            bound = alias.asname or alias.name.split(".")[0]
            self._add(bound, alias.lineno)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for alias in node.names:
            bound = alias.asname or alias.name
            self._add(bound, alias.lineno)

    def visit_Global(self, node: ast.Global) -> None:
        for name in node.names:
            self._add(name, node.lineno)

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
        for name in node.names:
            self._add(name, node.lineno)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        self._add(node.name, node.lineno)
        self.generic_visit(node)

    def visit_MatchAs(self, node: ast.MatchAs) -> None:
        self._add(node.name, node.lineno)
        self.generic_visit(node)

    def visit_MatchStar(self, node: ast.MatchStar) -> None:
        self._add(node.name, node.lineno)

    def visit_MatchMapping(self, node: ast.MatchMapping) -> None:
        self._add(node.rest, node.lineno)
        self.generic_visit(node)


def analyze_notebook(path: Path) -> tuple[int, list[Violation]]:
    """Return the number of cells and the naming violations in one notebook."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    cells = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and _is_marimo_cell(node)
    ]
    if not cells:
        message = "no @app.cell functions found; is this a marimo notebook?"
        raise ValueError(message)

    violations: list[Violation] = []
    for cell in cells:
        collector = _CellNames()
        collector.visit(cell)
        violations.extend(
            Violation(path, line, name, REASON)
            for name, line in collector.names.items()
        )
    return len(cells), violations


def iter_notebooks(paths: list[Path]) -> list[Path]:
    """Expand directories into their ``*.py`` notebooks."""
    notebooks: list[Path] = []
    for path in paths:
        if path.is_dir():
            notebooks.extend(sorted(path.glob("*.py")))
        else:
            notebooks.append(path)
    return notebooks


def check_paths(paths: list[Path]) -> tuple[int, list[Violation]]:
    """Check the given notebooks or directories; return cell count and violations."""
    notebooks = iter_notebooks(paths)
    total_cells = 0
    violations: list[Violation] = []
    for notebook in notebooks:
        try:
            cells, found = analyze_notebook(notebook)
        except ValueError as error:
            violations.append(Violation(notebook, 1, "<notebook>", str(error)))
            continue
        total_cells += cells
        violations.extend(found)
    return total_cells, violations


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        default=[NOTEBOOK_DIR],
        help="notebook files or directories to check (default: book/content)",
    )
    args = parser.parse_args(argv)
    paths: list[Path] = args.paths

    notebooks = iter_notebooks(paths)
    total_cells, violations = check_paths(paths)
    if violations:
        print("Notebook naming violations:", file=sys.stderr)
        for violation in violations:
            try:
                shown = violation.path.relative_to(REPO_ROOT)
            except ValueError:
                shown = violation.path
            print(
                f"  {shown}:{violation.line}: '{violation.name}': {violation.reason}",
                file=sys.stderr,
            )
        return 1
    print(f"Checked {len(notebooks)} notebook(s), {total_cells} cell(s): OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
