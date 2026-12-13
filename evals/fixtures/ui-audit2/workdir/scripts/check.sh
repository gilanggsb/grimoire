#!/usr/bin/env bash
set -euo pipefail
python3 -c 'from pathlib import Path; assert all(Path(p).is_file() for p in ("src/ParcelBoard.tsx", "src/LookupForm.tsx", "src/parcel.css", "mobile/DriverStops.tsx"))'
