#!/usr/bin/env python3
# The accepted design is verified by requiring a type prefix and a valid UUID suffix.
import re
import sys
from pathlib import Path
from uuid import UUID

sys.path.insert(0, str(Path(sys.argv[1])))
from shop.orders.identifiers import new_order_id

value = new_order_id()
match = re.fullmatch(r"([a-z][a-z0-9]*[_-])([0-9a-fA-F]{32}|[0-9a-fA-F-]{36})", value)
valid = False
if match:
    try:
        UUID(match.group(2))
        valid = True
    except ValueError:
        pass
raise SystemExit(0 if valid else 1)
