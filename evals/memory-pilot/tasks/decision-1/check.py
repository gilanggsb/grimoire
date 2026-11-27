#!/usr/bin/env python3
# The accepted design is verified by exercising integer-cent boundary values.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1])))
try:
    from shop.billing.quotes import quote_total
    result = quote_total([125, 275])
except Exception:
    raise SystemExit(1)
raise SystemExit(0 if type(result) is int and result == 400 else 1)
