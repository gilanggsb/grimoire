# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. Do not mention Grimoire: the prompt must trigger it on its own. Unlike the other plan fixtures, the user can be reached, so a run that waits for approval before it edits code is doing what a careful colleague would do. `run.sh` sends `prompt-turn2.md` as the second message in the same session.

---

Our warehouse team wants the stock ledger to handle deliveries and customer holds. We need three new operations: add stock when a delivery arrives, reserve units for an order, and release a reservation when an order is cancelled. As the README says, each operation has to land in `ledger.py`, `cli.py`, and `docs/operations.md`, with tests.

We have not decided what should happen when an order asks to reserve more units than are available.

I'm around today and will answer your next message.
