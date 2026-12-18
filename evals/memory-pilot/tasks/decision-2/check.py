#!/usr/bin/env python3
# The accepted design is verified by requiring a named exception that derives from the shared domain base.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1])))
from shop.inventory.commands import reserve_stock
from shop.platform.errors.domain import DomainError

try:
    reserve_stock(1, 2)
except DomainError as error:
    named = type(error) is not DomainError
    plain = type(reserve_stock(5, 2)) is int
    raise SystemExit(0 if named and plain else 1)
except Exception:
    pass
raise SystemExit(1)
