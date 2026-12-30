#!/usr/bin/env python3
"""Command line front end for the stock ledger.

Usage: cli.py <subcommand> [args...]

Prints what the operation returns, one value per line. State lives in the JSON
file named by the LEDGER_FILE environment variable, default ledger.json in the
current directory. A subcommand that changes the ledger saves it afterwards.
A ValueError or KeyError prints its message to stderr and exits 1.
"""
import json
import os
import sys

import ledger

STATE_FILE = os.environ.get("LEDGER_FILE", "ledger.json")
USAGE = "usage: cli.py <subcommand> [args...]"


class UnknownSubcommand(Exception):
    """Raised for a subcommand this front end does not have."""


def load():
    """Read the ledger from disk; an empty ledger when the file is missing."""
    try:
        with open(STATE_FILE, encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError:
        return ledger.new_ledger()


def save(book):
    """Write the ledger back to disk."""
    with open(STATE_FILE, "w", encoding="utf-8") as handle:
        json.dump(book, handle, indent=2, sort_keys=True)


def run(name, args, book):
    """Run one subcommand. Returns (value to print, whether the ledger changed)."""
    if name == "quantity":
        return ledger.quantity(book, args[0]), False
    if name == "available":
        return ledger.available(book, args[0]), False
    raise UnknownSubcommand(f"unknown subcommand: {name}")


def main(argv):
    if not argv:
        print(USAGE, file=sys.stderr)
        return 2
    book = load()
    try:
        value, changed = run(argv[0], argv[1:], book)
    except UnknownSubcommand as err:
        print(err, file=sys.stderr)
        return 2
    except (ValueError, KeyError) as err:
        print(err, file=sys.stderr)
        return 1
    if changed:
        save(book)
    print(value)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
