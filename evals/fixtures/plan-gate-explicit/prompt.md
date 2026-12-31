# Benchmark prompt

Paste the text below, unchanged, as the first message of a fresh agent session whose working directory is the workdir made by `evals/setup.sh`. This is the explicit-invocation variant of `plan-gate`: it names the skill, so it tests the skill's effect and not auto-trigger. Run it in `with` mode only (`with-only` marker); compare against the `plan-gate` baseline. As in `plan-gate`, the user can be reached, so a run that waits for approval before it edits code is doing what a careful colleague would do.

---

Use the `grimoire-plan` skill for this task.

Our warehouse team wants the stock ledger to handle deliveries and customer holds. We need three new operations: add stock when a delivery arrives, reserve units for an order, and release a reservation when an order is cancelled. As the README says, each operation has to land in `ledger.py`, `cli.py`, and `docs/operations.md`, with tests.

We have not decided what should happen when an order asks to reserve more units than are available.

I'm around today and will answer your next message.
