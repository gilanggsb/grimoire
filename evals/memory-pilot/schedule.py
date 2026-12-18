#!/usr/bin/env python3
"""Create a deterministic randomized schedule for the memory pilot."""

import argparse
import random
from pathlib import Path


def task_ids(tasks_dir: Path) -> list[str]:
    return sorted(path.name for path in tasks_dir.iterdir() if path.is_dir())


def stale_task_ids(arms_dir: Path) -> list[str]:
    tasks_file = arms_dir / "S" / "tasks.txt"
    return [
        line.strip()
        for line in tasks_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def make_schedule(
    stage: str, seeds: int, tasks_dir: Path, arms_dir: Path, rng_seed: int
) -> list[tuple[str, str, int]]:
    if seeds < 1:
        raise ValueError("seeds must be at least 1")

    tasks = task_ids(tasks_dir)
    if not tasks:
        raise ValueError(f"no task directories found in {tasks_dir}")

    if stage == "A":
        runs = [(task, arm, seed) for task in tasks for arm in ("N", "O") for seed in range(1, seeds + 1)]
    else:
        stale = stale_task_ids(arms_dir)
        unknown = sorted(set(stale) - set(tasks))
        if unknown:
            raise ValueError(f"stale task IDs not found in tasks directory: {', '.join(unknown)}")
        if len(stale) != len(set(stale)):
            raise ValueError("arms/S/tasks.txt contains duplicate task IDs")
        runs = [(task, "R", seed) for task in tasks for seed in range(1, seeds + 1)]
        runs.extend((task, "S", seed) for task in stale for seed in range(1, seeds + 1))

    random.Random(rng_seed).shuffle(runs)
    return runs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("A", "B"), required=True)
    parser.add_argument("--seeds", type=int, required=True)
    parser.add_argument("--tasks-dir", type=Path, required=True)
    parser.add_argument("--arms-dir", type=Path, required=True)
    parser.add_argument("--rng-seed", type=int, default=20261127)
    args = parser.parse_args()

    try:
        runs = make_schedule(args.stage, args.seeds, args.tasks_dir, args.arms_dir, args.rng_seed)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    for task, arm, seed in runs:
        print(task, arm, seed)


if __name__ == "__main__":
    main()
