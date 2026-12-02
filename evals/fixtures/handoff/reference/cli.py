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
    renderer = render_csv if args.format == "csv" else render_text
    sys.stdout.write(renderer(rows) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
