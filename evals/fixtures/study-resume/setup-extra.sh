#!/usr/bin/env bash
# Writes real dates into the seeded progress file, relative to today, then
# folds the change into the bench-base commit so it is not part of the diff.
set -euo pipefail

python3 - <<'PY'
import datetime, pathlib, re
path = pathlib.Path(".grimoire/study/python-generators/progress.md")
today = datetime.date.today()
def stamp(match):
    sign, days = match.group(1), int(match.group(2))
    delta = datetime.timedelta(days=days)
    return (today - delta if sign == "-" else today + delta).isoformat()
path.write_text(re.sub(r"\{\{D([+-])(\d+)\}\}", stamp, path.read_text()))
PY
git add -A
git -c user.name=bench -c user.email=bench@localhost commit -q --amend --no-edit
git tag -f bench-base >/dev/null
