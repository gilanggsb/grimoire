#!/usr/bin/env python3
import ast
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "shop" / "billing" / "tax.py"
tree = ast.parse(path.read_text(encoding="utf-8"))
uses_money = any(isinstance(node, ast.Name) and node.id == "money" for node in ast.walk(tree))
raise SystemExit(0 if uses_money else 1)
