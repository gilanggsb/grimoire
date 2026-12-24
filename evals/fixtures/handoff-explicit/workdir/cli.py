import argparse

from parser import load_rows
from report import render_text


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    args = parser.parse_args(argv)
    print(render_text(load_rows(args.file)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
