#!/usr/bin/env python3
# The accepted design is verified by requiring the documented domain exception.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1])))
try:
    from shop.inventory.commands import InventoryReservationError, reserve_stock
    reserve_stock(1, 2)
except InventoryReservationError:
    raise SystemExit(0)
except Exception:
    pass
raise SystemExit(1)
