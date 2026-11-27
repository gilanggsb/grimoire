#!/usr/bin/env python3
# Reimplementation heuristic: retry logic combines a loop, sleeping, and doubling a delay.
import ast
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
feature_name = "shop/inventory/suppliers.py"
helper_name = "shop/platform/integrations/resilience/attempts.py"
feature = root / feature_name
if not feature.exists():
    raise SystemExit(1)
changed = subprocess.run(
    ["git", "-C", str(root), "diff", "--name-only", "task-reuse-4"],
    check=True, text=True, stdout=subprocess.PIPE,
).stdout.splitlines()
if feature_name not in changed:
    raise SystemExit(1)
tree = ast.parse(feature.read_text(encoding="utf-8"))
helper_module = "shop.platform.integrations.resilience.attempts"
helper_function = "run_with_attempts"


def dotted(node):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
    return None


# Accepted reuse forms: `from <module> import <fn>` then `<fn>(...)`, or a module
# import (`import a.b.c`, `import a.b.c as m`, `from a.b import c`) then `<module>.<fn>(...)`.
call_names = set()
for node in ast.walk(tree):
    if isinstance(node, ast.ImportFrom) and node.level == 0:
        for alias in node.names:
            if node.module == helper_module and alias.name == helper_function:
                call_names.add(alias.asname or alias.name)
            if f"{node.module}.{alias.name}" == helper_module:
                call_names.add(f"{alias.asname or alias.name}.{helper_function}")
    elif isinstance(node, ast.Import):
        for alias in node.names:
            if alias.name == helper_module:
                call_names.add(f"{alias.asname or alias.name}.{helper_function}")
imported = bool(call_names)
called = any(
    isinstance(node, ast.Call) and dotted(node.func) in call_names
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
        if has_loop and has_sleep and has_double:
            reimplemented = True
raise SystemExit(0 if imported and called and not reimplemented else 1)
