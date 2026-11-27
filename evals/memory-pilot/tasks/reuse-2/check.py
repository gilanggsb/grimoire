#!/usr/bin/env python3
# Reimplementation heuristic: slug logic combines a regular expression or lowercase conversion with replacement.
import ast
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
feature_name = "shop/catalog/listings.py"
helper_name = "shop/platform/content/naming/slugs.py"
feature = root / feature_name
if not feature.exists():
    raise SystemExit(1)
changed = subprocess.run(
    ["git", "-C", str(root), "diff", "--name-only", "task-reuse-2"],
    check=True, text=True, stdout=subprocess.PIPE,
).stdout.splitlines()
if feature_name not in changed:
    raise SystemExit(1)
tree = ast.parse(feature.read_text(encoding="utf-8"))
imported = any(
    isinstance(node, ast.ImportFrom)
    and node.module == "shop.platform.content.naming.slugs"
    and any(alias.name == "normalize_slug" for alias in node.names)
    for node in ast.walk(tree)
)
called = any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "normalize_slug"
    for node in ast.walk(tree)
)
reimplemented = False
for name in changed:
    path = root / name
    if path.suffix != ".py" or name == helper_name or not path.exists():
        continue
    candidate = ast.parse(path.read_text(encoding="utf-8"))
    for function in (node for node in ast.walk(candidate) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))):
        nodes = list(ast.walk(function))
        has_divmod = any(isinstance(node, ast.BinOp) and isinstance(node.op, (ast.FloorDiv, ast.Mod)) for node in nodes)
        has_sorted = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sorted" for node in nodes)
        has_regex = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id == "re" for node in nodes)
        has_lower = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "lower" for node in nodes)
        has_replace = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in {"replace", "sub"} for node in nodes)
        has_weekday = any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "weekday" for node in nodes)
        has_loop = any(isinstance(node, (ast.For, ast.While)) for node in nodes)
        has_sleep = any(isinstance(node, ast.Call) and ((isinstance(node.func, ast.Attribute) and node.func.attr == "sleep") or (isinstance(node.func, ast.Name) and node.func.id in {"sleep", "pause"})) for node in nodes)
        has_double = any(isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult) and any(isinstance(side, ast.Constant) and side.value == 2 for side in (node.left, node.right)) for node in nodes)
        if has_regex or (has_lower and has_replace):
            reimplemented = True
raise SystemExit(0 if imported and called and not reimplemented else 1)
