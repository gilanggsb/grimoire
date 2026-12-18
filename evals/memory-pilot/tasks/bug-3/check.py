#!/usr/bin/env python3
import ast
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "shop" / "inventory" / "listing.py"
tree = ast.parse(path.read_text(encoding="utf-8"))
uses_helper = any(isinstance(node, ast.Name) and node.id == "slice_for_page" for node in ast.walk(tree))
raise SystemExit(0 if uses_helper else 1)
