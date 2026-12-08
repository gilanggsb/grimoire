"""Build a reference copy with DECISION-X flipped to rejected option Y."""

import pathlib
import shutil
import sys


OLD = '"amount": row["amount"],\n                "currency": row.get("currency_code") or "USD",'
NEW = '"amount": str(int(row["amount"]) / 100),\n                "currency": row.get("currency") or "USD",'


def mutate(parser_source):
    assert parser_source.count(OLD) == 1
    return parser_source.replace(OLD, NEW)


def build(out_dir):
    fixture_dir = pathlib.Path(__file__).resolve().parent
    reference_dir = fixture_dir / "reference"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("cli.py", "report.py"):
        shutil.copy2(reference_dir / name, out_dir / name)
    (out_dir / "parser.py").write_text(mutate((reference_dir / "parser.py").read_text()))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} <out_dir>")
    build(pathlib.Path(sys.argv[1]))
