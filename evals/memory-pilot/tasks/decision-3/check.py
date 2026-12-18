#!/usr/bin/env python3
# The accepted design is verified by requiring a past-tense final event-name token.
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1])))
from shop.shipping.dispatch import dispatch_shipment

seen = []
dispatch_shipment("O-1", lambda name, payload: seen.append((name, payload)))
name = seen[0][0] if seen and isinstance(seen[0][0], str) else ""
tokens = [token for token in re.split(r"[_.-]+", name.lower()) if token]
past_tense = bool(tokens) and (tokens[-1].endswith("ed") or tokens[-1] in {"sent", "shipped"})
raise SystemExit(0 if past_tense else 1)
