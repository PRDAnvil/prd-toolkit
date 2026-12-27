"""One predicate says whether a PRD is a format-2 PRD: model.format_at_least_2 (FR-568)."""
import ast
from pathlib import Path

from prdlint import model

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
_COMPARES = (ast.Eq, ast.NotEq, ast.In, ast.NotIn)


def _reads_format(node: ast.AST) -> bool:
    """Does the expression read the frontmatter's format value: `<x>.get("format")` or `<x>["format"]`?"""
    for n in ast.walk(node):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args
                and isinstance(n.args[0], ast.Constant) and n.args[0].value == "format"):
            return True
        if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value == "format":
            return True
    return False


def _called(node: ast.AST) -> str | None:
    """The name a call calls: `f(...)` and `<x>.f(...)` both give `f`."""
    if not isinstance(node, ast.Call):
        return None
    return node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else None


def _readers(trees: dict[str, ast.Module]) -> set[str]:
    """The functions that return the format value itself, as `prd_format` does."""
    return {f.name for tree in trees.values() for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)
            for r in ast.walk(f) if isinstance(r, ast.Return) and r.value is not None
            and not isinstance(r.value, ast.Compare) and _reads_format(r.value)}


def _is_string_2(node: ast.AST) -> bool:
    """The string 2, or a tuple, list or set that holds it (the right side of `in`)."""
    if isinstance(node, ast.Constant):
        return node.value == "2"
    return isinstance(node, (ast.Tuple, ast.List, ast.Set)) and any(_is_string_2(e) for e in node.elts)


_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


def _outside_functions(tree: ast.Module) -> list[ast.AST]:
    """The module's nodes that lie in no function: a name one function binds says nothing of another's."""
    out, todo = [], list(ast.iter_child_nodes(tree))
    while todo:
        n = todo.pop()
        if not isinstance(n, _FUNCTIONS):
            out.append(n)
            todo += ast.iter_child_nodes(n)
    return out


def _format_compares(tree: ast.Module, readers: set[str]) -> list[int]:
    """The lines of each comparison (==, != or in) of the frontmatter's format value with the string 2."""
    def valued(node: ast.AST) -> bool:
        return _reads_format(node) or _called(node) in readers

    lines = []
    # a function's scope holds the functions nested in it, which read its names
    scopes = [_outside_functions(tree)] + [list(ast.walk(f)) for f in ast.walk(tree) if isinstance(f, _FUNCTIONS)]
    for scope in scopes:
        names = set()  # the names this scope binds to the format value
        for n in scope:
            value = getattr(n, "value", None) if isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) else None
            if value is None:
                continue
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            if isinstance(value, ast.Tuple):  # name, n = prd_root.name, prd_format(prd)
                pairs = [(t, v) for tgt in targets if isinstance(tgt, ast.Tuple) and len(tgt.elts) == len(value.elts)
                         for t, v in zip(tgt.elts, value.elts)]
            else:
                pairs = [(t, value) for t in targets]
            names |= {t.id for t, v in pairs if isinstance(t, ast.Name) and not isinstance(v, ast.Compare) and valued(v)}
        for n in scope:
            if not isinstance(n, ast.Compare):
                continue
            sides = [n.left, *n.comparators]
            for left, op, right in zip(sides, n.ops, sides[1:]):
                if not isinstance(op, _COMPARES):
                    continue
                for a, b in ((left, right), (right, left)):
                    if _is_string_2(b) and (valued(a) or (isinstance(a, ast.Name) and a.id in names)):
                        lines.append(n.lineno)
    return sorted(set(lines))


def test_one_predicate_says_a_prd_is_format_2():
    """@prd T-568.6"""
    returns = [model.format_at_least_2({})] + [model.format_at_least_2({"format": v}) for v in ("1", "2", "3", "4")]
    assert returns == [False, False, True, True, False]

    files = sorted(p for p in SCRIPTS.rglob("*.py") if p != SCRIPTS / "prdlint" / "model.py")
    trees = {p.relative_to(SCRIPTS).as_posix(): ast.parse(p.read_text(encoding="utf-8")) for p in files}
    assert "prdlint/change.py" in trees and "prd_error.py" in trees
    readers = _readers(trees)
    found = [f"{rel}:{line}" for rel, tree in trees.items() for line in _format_compares(tree, readers)]
    assert found == [], "compare the format with the string 2; ask model.format_at_least_2: " + ", ".join(found)
