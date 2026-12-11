import argparse
import sys

from parser import filter_since, load_rows
from report import render_csv, render_text


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--since")
    parser.add_argument("--format", choices=("text", "csv"), default="text")
    args = parser.parse_args(argv)
    try:
        rows = filter_since(load_rows(args.file), args.since)
    except ValueError as exc:
        parser.error(str(exc))
    if args.format == "csv":
        rows = [row for row in rows if row.get("status", "ok") != "void"]
        output = render_csv(rows)
    else:
        output = render_text(rows)
    sys.stdout.write(output + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
