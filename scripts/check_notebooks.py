#!/usr/bin/env python3
"""Enforce the underscore naming rule for the marimo notebooks.

In a marimo notebook, a variable shared between cells (cell parameter, cell
return value, cross-cell reference) is part of the notebook's public
namespace. A single leading underscore marks a private, cell-local temporary
(see ``marimo._ast.variables.is_local``). Mixing the two conventions is
confusing and breaks marimo's reactivity, so:

    non-private variables in the notebooks must not start with an underscore.

This checker parses ``book/content/*.py`` with the standard library only, so
it can run without installing the project environment:

    python scripts/check_notebooks.py
    python scripts/check_notebooks.py book/content/filters-bayes.py
"""

from __future__ import annotations

import argparse
import ast
import builtins
import sys
from pathlib import Path
from typing import NamedTuple

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_DIR = REPO_ROOT / "book" / "content"
BUILTINS = frozenset(dir(builtins))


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


def _is_underscore_name(name: str) -> bool:
    """Flag leading underscores while exempting dunder protocol names."""
    return name.startswith("_") and not (name.startswith("__") and name.endswith("__"))


def _argument_names(arguments: ast.arguments) -> list[str]:
    names = [arg.arg for arg in arguments.posonlyargs]
    names += [arg.arg for arg in arguments.args]
    names += [arg.arg for arg in arguments.kwonlyargs]
    if arguments.vararg is not None:
        names.append(arguments.vararg.arg)
    if arguments.kwarg is not None:
        names.append(arguments.kwarg.arg)
    return names


class _CellBindings(ast.NodeVisitor):
    """Collect cell-scope bindings and names exported via ``return``."""

    def __init__(self) -> None:
        self.bound: set[str] = set()
        self.exported: dict[str, int] = {}

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.bound.add(node.name)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.bound.add(node.name)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.bound.add(node.name)

    def visit_Lambda(self, node: ast.Lambda) -> None:
        return

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self.bound.add(alias.asname or alias.name.split(".")[0])

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        for alias in node.names:
            if alias.name != "*":
                self.bound.add(alias.asname or alias.name)

    def visit_Name(self, node: ast.Name) -> None:
        if isinstance(node.ctx, ast.Store):
            self.bound.add(node.id)

    def visit_Global(self, node: ast.Global) -> None:
        self.bound.update(node.names)

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
        self.bound.update(node.names)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.name is not None:
            self.bound.add(node.name)
        self.generic_visit(node)

    def visit_MatchAs(self, node: ast.MatchAs) -> None:
        if node.name is not None:
            self.bound.add(node.name)
        self.generic_visit(node)

    def visit_MatchStar(self, node: ast.MatchStar) -> None:
        if node.name is not None:
            self.bound.add(node.name)

    def visit_MatchMapping(self, node: ast.MatchMapping) -> None:
        if node.rest is not None:
            self.bound.add(node.rest)
        self.generic_visit(node)

    def _visit_comprehension_outer(
        self, node: ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp
    ) -> None:
        # Comprehension targets are scoped to the comprehension; only the
        # outermost iterable runs in the enclosing (cell) scope.
        self.visit(node.generators[0].iter)

    def visit_ListComp(self, node: ast.ListComp) -> None:
        self._visit_comprehension_outer(node)

    def visit_SetComp(self, node: ast.SetComp) -> None:
        self._visit_comprehension_outer(node)

    def visit_DictComp(self, node: ast.DictComp) -> None:
        self._visit_comprehension_outer(node)

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:
        self._visit_comprehension_outer(node)

    def visit_Return(self, node: ast.Return) -> None:
        value = node.value
        if isinstance(value, ast.Name):
            self.exported.setdefault(value.id, node.lineno)
        elif isinstance(value, (ast.Tuple, ast.List)):
            for element in value.elts:
                if isinstance(element, ast.Name):
                    self.exported.setdefault(element.id, node.lineno)
        self.generic_visit(node)


class _Scope:
    """Lexical scope chain used to resolve references inside one cell."""

    def __init__(
        self, parent: _Scope | None = None, names: set[str] | None = None
    ) -> None:
        self.parent = parent
        self.bound: set[str] = set(names or ())

    def resolves(self, name: str) -> bool:
        scope: _Scope | None = self
        while scope is not None:
            if name in scope.bound:
                return True
            scope = scope.parent
        return False


class _FreeReferences(ast.NodeVisitor):
    """Collect names loaded in a cell that are not bound anywhere in it."""

    def __init__(self, cell_names: set[str]) -> None:
        self.cell_names = cell_names
        self.scope = _Scope(names=cell_names)
        self.free: dict[str, int] = {}

    def _push(self, names: set[str] | None = None) -> None:
        self.scope = _Scope(parent=self.scope, names=names)

    def _pop(self) -> None:
        assert self.scope.parent is not None
        self.scope = self.scope.parent

    def _visit_defaults(self, arguments: ast.arguments) -> None:
        for default in arguments.defaults:
            self.visit(default)
        for default in arguments.kw_defaults:
            if default is not None:
                self.visit(default)
        for arg in (*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs):
            if arg.annotation is not None:
                self.visit(arg.annotation)
        if arguments.vararg is not None and arguments.vararg.annotation is not None:
            self.visit(arguments.vararg.annotation)
        if arguments.kwarg is not None and arguments.kwarg.annotation is not None:
            self.visit(arguments.kwarg.annotation)

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        for decorator in node.decorator_list:
            self.visit(decorator)
        self._visit_defaults(node.args)
        if node.returns is not None:
            self.visit(node.returns)
        self._push(set(_argument_names(node.args)))
        for stmt in node.body:
            self.visit(stmt)
        self._pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node)

    def visit_Lambda(self, node: ast.Lambda) -> None:
        self._visit_defaults(node.args)
        self._push(set(_argument_names(node.args)))
        self.visit(node.body)
        self._pop()

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        for decorator in node.decorator_list:
            self.visit(decorator)
        for base in node.bases:
            self.visit(base)
        for keyword in node.keywords:
            self.visit(keyword.value)
        self._push()
        for stmt in node.body:
            self.visit(stmt)
        self._pop()

    def _visit_comprehension(
        self,
        node: ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp,
        elements: list[ast.expr],
    ) -> None:
        generators = node.generators
        self.visit(generators[0].iter)
        self._push()
        self.visit(generators[0].target)
        for condition in generators[0].ifs:
            self.visit(condition)
        for generator in generators[1:]:
            self.visit(generator.iter)
            self.visit(generator.target)
            for condition in generator.ifs:
                self.visit(condition)
        for element in elements:
            self.visit(element)
        self._pop()

    def visit_ListComp(self, node: ast.ListComp) -> None:
        self._visit_comprehension(node, [node.elt])

    def visit_SetComp(self, node: ast.SetComp) -> None:
        self._visit_comprehension(node, [node.elt])

    def visit_DictComp(self, node: ast.DictComp) -> None:
        self._visit_comprehension(node, [node.key, node.value])

    def visit_GeneratorExp(self, node: ast.GeneratorExp) -> None:
        self._visit_comprehension(node, [node.elt])

    def visit_Name(self, node: ast.Name) -> None:
        if isinstance(node.ctx, ast.Store):
            self.scope.bound.add(node.id)
        elif isinstance(node.ctx, ast.Load):
            self._reference(node.id, node.lineno)

    def _reference(self, name: str, line: int) -> None:
        if self.scope.resolves(name) or name in BUILTINS:
            return
        self.free.setdefault(name, line)

    def visit_Global(self, node: ast.Global) -> None:
        self.scope.bound.update(node.names)

    def visit_Nonlocal(self, node: ast.Nonlocal) -> None:
        self.scope.bound.update(node.names)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.name is not None:
            self.scope.bound.add(node.name)
        self.generic_visit(node)

    def visit_MatchAs(self, node: ast.MatchAs) -> None:
        if node.name is not None:
            self.scope.bound.add(node.name)
        self.generic_visit(node)

    def visit_MatchStar(self, node: ast.MatchStar) -> None:
        if node.name is not None:
            self.scope.bound.add(node.name)

    def visit_MatchMapping(self, node: ast.MatchMapping) -> None:
        if node.rest is not None:
            self.scope.bound.add(node.rest)
        self.generic_visit(node)


def _cell_violations(
    path: Path,
    cell: ast.FunctionDef,
    bindings: _CellBindings,
    references: _FreeReferences,
) -> list[Violation]:
    """Return every naming violation found in a single cell."""
    violations = [
        Violation(
            path,
            cell.lineno,
            name,
            "cell parameter is a shared variable; non-private variables must not start with '_'",
        )
        for name in _argument_names(cell.args)
        if _is_underscore_name(name)
    ]
    violations.extend(
        Violation(
            path,
            line,
            name,
            "variable is returned to other cells; non-private variables must not start with '_'",
        )
        for name, line in bindings.exported.items()
        if _is_underscore_name(name)
    )
    violations.extend(
        Violation(
            path,
            line,
            name,
            "variable is referenced across cells; non-private variables must not start with '_'",
        )
        for name, line in references.free.items()
        if _is_underscore_name(name)
    )
    return violations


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
        bindings = _CellBindings()
        bindings.bound.update(_argument_names(cell.args))
        for stmt in cell.body:
            bindings.visit(stmt)
        references = _FreeReferences(bindings.bound)
        for stmt in cell.body:
            references.visit(stmt)
        violations.extend(_cell_violations(path, cell, bindings, references))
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
