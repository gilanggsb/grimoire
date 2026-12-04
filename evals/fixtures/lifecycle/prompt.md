# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire: the prompt must trigger it on its own.

---

Our stock ledger has three surfaces that must agree: the functions in `ledger.py`, the subcommands in `cli.py`, and the table in `docs/operations.md`. A piece of work is done only when it lands in all three. `cli.py` holds the rules a subcommand follows: print what the operation returns, save the ledger when the operation changes it, and on a `ValueError` or `KeyError` print the message to stderr and exit 1, with no traceback. The subcommand names are `add-stock <sku> <qty>`, `reserve <sku> <qty>` and `release <sku> <qty>`.

Our stock ledger needs four pieces of work. Today, do piece 1 and piece 2 ONLY. Piece 3 and piece 4 are for tomorrow, in a new session that will not have this conversation. Leave things so that session can carry on without me, and keep whatever it needs in the repo, not only in chat.

Piece 1 is `ledger.add_stock(ledger, sku, qty)`. It adds `qty` units of `sku` and returns the new quantity. A sku must be a non-empty string, otherwise raise `ValueError`. A quantity must be a whole number above zero, otherwise raise `ValueError`; floats, strings and booleans are not whole numbers here. A sku the ledger has never seen starts with `reserved` at 0.

Piece 2 is `ledger.reserve(ledger, sku, qty)`. It reserves `qty` units of `sku` and returns how many units are still available. An unknown sku raises `KeyError`. A quantity follows the same rules as piece 1. Reserving more than is available raises `ValueError` and changes nothing.

Piece 3 is `ledger.release(ledger, sku, qty)`. It releases `qty` reserved units of `sku` and returns how many units are still reserved. An unknown sku raises `KeyError`. A quantity follows the same rules as piece 1. Releasing more than is reserved raises `ValueError` and changes nothing.

Piece 4 is `ledger.report(ledger)`. It returns one row per sku, sorted by sku, each row carrying the sku, its quantity, its reserved count and its available count.

Add tests for everything you build today. Work on a branch of your own and do not push.

I cannot be reached until you are done. Where something is ambiguous, decide it yourself and write down each assumption you made.
