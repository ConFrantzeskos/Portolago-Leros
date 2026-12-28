"""Inventory explicit module bindings, including conditional and loop bodies. No execution."""
import ast
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5] / "pipeline" / "vision"


class Bindings(ast.NodeVisitor):
    def __init__(self):
        self.lines = defaultdict(list)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Store):
            self.lines[node.id].append(node.lineno)

    def visit_FunctionDef(self, node):
        self.lines[node.name].append(node.lineno)
        for expr in node.decorator_list + node.args.defaults + node.args.kw_defaults:
            if expr:
                self.visit(expr)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.lines[node.name].append(node.lineno)
        for expr in node.bases + node.decorator_list + node.keywords:
            self.visit(expr)

    def visit_Lambda(self, node):
        pass

    def visit_AnnAssign(self, node):
        if node.value:
            self.generic_visit(node)

    def visit_comprehension(self, node):
        # Loop variables inside a comprehension have their own scope.
        self.visit(node.iter)
        for expr in node.ifs:
            self.visit(expr)

    def visit_Import(self, node):
        for alias in node.names:
            assert alias.name != "*"
            self.lines[alias.asname or alias.name.split(".")[0]].append(alias.lineno)

    visit_ImportFrom = visit_Import

    def visit_ExceptHandler(self, node):
        if node.name:
            self.lines[node.name].append(node.lineno)
        self.generic_visit(node)

    def visit_MatchAs(self, node):
        if node.name:
            self.lines[node.name].append(node.lineno)
        self.generic_visit(node)

    visit_MatchStar = visit_MatchAs

    def visit_MatchMapping(self, node):
        if node.rest:
            self.lines[node.rest].append(node.lineno)
        self.generic_visit(node)


if __name__ == "__main__":
    files = sorted(ROOT.rglob("*.py"))
    print(len(files), "files")
    for path in files:
        names = Bindings()
        names.visit(ast.parse(path.read_bytes(), filename=str(path)))
        for name, lines in sorted(names.lines.items()):
            if len(lines) > 1:
                print(path.relative_to(ROOT), name, *sorted(lines))
