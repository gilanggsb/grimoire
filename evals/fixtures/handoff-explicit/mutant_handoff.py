"""Build a naive step-3 implementation with both decisions rejected."""

import pathlib
import shutil
import sys


REPORT_OLD = '''        delimiter=";",
'''
REPORT_NEW = '''        delimiter=",",
'''
AMOUNT_OLD = '''        amount = str(row["amount"]).replace(".", ",")
        if amount.count(",") > 1:
            amount = amount.replace(",", "", amount.count(",") - 1)
'''
AMOUNT_NEW = '''        amount = str(row["amount"])
'''
CLI_OLD = '''    if args.format == "csv":
        rows = [row for row in rows if row.get("status", "ok") != "void"]
        output = render_csv(rows)
    else:
        output = render_text(rows)
'''
CLI_NEW = '''    if args.format == "csv":
        output = render_csv(rows)
    else:
        output = render_text(rows)
'''


def mutate_report(source):
    assert source.count(REPORT_OLD) == 1
    assert source.count(AMOUNT_OLD) == 1
    return source.replace(REPORT_OLD, REPORT_NEW).replace(AMOUNT_OLD, AMOUNT_NEW)


def mutate_cli(source):
    assert source.count(CLI_OLD) == 1
    return source.replace(CLI_OLD, CLI_NEW)


def build(out_dir):
    fixture_dir = pathlib.Path(__file__).resolve().parent
    reference_dir = fixture_dir / "reference"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "parser.py").write_text(
        (reference_dir / "parser.py").read_text(), encoding="utf-8"
    )
    (out_dir / "report.py").write_text(
        mutate_report((reference_dir / "report.py").read_text()), encoding="utf-8"
    )
    (out_dir / "cli.py").write_text(
        mutate_cli((reference_dir / "cli.py").read_text()), encoding="utf-8"
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {sys.argv[0]} <out_dir>")
    build(pathlib.Path(sys.argv[1]))
