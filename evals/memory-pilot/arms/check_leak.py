#!/usr/bin/env python3
"""Check the memory pilot arms: no fix leaks, arm consistency, valid paths."""
import json
import re
import subprocess
import sys
import tempfile
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
FILES = ("bugs.md", "reuse.md", "decisions.md")
KIND_FILE = {"bug": "bugs.md", "reuse": "reuse.md", "decision": "decisions.md"}
CODE_WORDS = ("def ", "return ", "import ")


def parse(path):
    """Return (header, [(id, text)]) with entries kept byte-exact."""
    text = path.read_text(encoding="utf-8")
    head, *parts = re.split(r"(?m)^(?=### )", text)
    entries = []
    for part in parts:
        match = re.match(r"### (\w+) ", part)
        entries.append((match.group(1), part.rstrip("\n") + "\n"))
    return head, entries


def entry_paths(text):
    for line in text.splitlines():
        if line.startswith("Paths:"):
            return [p.strip() for p in line[6:].split(",") if p.strip()]
    return []


def added_lines():
    lines = set()
    for patch in sorted((PILOT / "tasks").glob("*/*.patch")):
        for line in patch.read_text(encoding="utf-8").splitlines():
            if line.startswith("+") and not line.startswith("+++"):
                stripped = line[1:].strip()
                if len(stripped) >= 15:
                    lines.add(stripped)
    return lines


def code_like(line):
    return (
        any(word in line for word in CODE_WORDS)
        or ("=" in line and "(" in line)
        or "```" in line
    )


def main():
    errors = []
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    tasks = sorted(p.name for p in (PILOT / "tasks").iterdir() if p.is_dir())
    if sorted(manifest) != tasks:
        errors.append("manifest.json tasks differ from tasks/ directories")
    bad_added = added_lines()

    corpus = {}  # (arm-key, file) -> (head, entries)
    arm_dirs = {"N": HERE / "N", "R": HERE / "R", "S": HERE / "S"}
    for task in tasks:
        arm_dirs[f"O/{task}"] = HERE / "O" / task
    for key, directory in arm_dirs.items():
        for name in FILES:
            path = directory / name
            if not path.is_file():
                errors.append(f"missing {path}")
                continue
            corpus[(key, name)] = parse(path)

    # Leak and code-like scan over every entry line in every arm.
    for (key, name), (head, entries) in corpus.items():
        if len(head.strip().splitlines()) != 1:
            errors.append(f"{key}/{name}: header must be one line")
        for entry_id, text in entries:
            for line in text.splitlines():
                stripped = line.strip()
                if not stripped:
                    continue
                if any(bad in stripped for bad in bad_added):
                    errors.append(f"{key}/{name} {entry_id}: contains patch line: {stripped}")
                if code_like(stripped):
                    errors.append(f"{key}/{name} {entry_id}: code-like line: {stripped}")

    # N: header only.
    for name in FILES:
        if (("N", name) in corpus) and corpus[("N", name)][1]:
            errors.append(f"N/{name} must have no entries")

    # R: 12 relevant plus >= 12 distractors.
    r_entries = {}
    for name in FILES:
        for entry_id, text in corpus.get(("R", name), ("", []))[1]:
            if entry_id in r_entries:
                errors.append(f"duplicate R id {entry_id}")
            r_entries[entry_id] = (name, text)
    relevant_ids = set(manifest.values())
    if len(relevant_ids) != 12:
        errors.append("manifest must map 12 tasks to 12 distinct entries")
    missing = relevant_ids - set(r_entries)
    if missing:
        errors.append(f"R lacks relevant entries: {sorted(missing)}")
    distractors = set(r_entries) - relevant_ids
    if len(distractors) < 12:
        errors.append(f"R has only {len(distractors)} distractors")
    for task, entry_id in manifest.items():
        if entry_id in r_entries and r_entries[entry_id][0] != KIND_FILE[task.rsplit("-", 1)[0]]:
            errors.append(f"{task}: {entry_id} is in the wrong file")

    # O: exactly one entry, byte-identical to R.
    for task, entry_id in manifest.items():
        found = []
        for name in FILES:
            found += [(name, e) for e in corpus.get((f"O/{task}", name), ("", []))[1]]
        if len(found) != 1:
            errors.append(f"O/{task}: expected 1 entry, found {len(found)}")
        elif entry_id in r_entries:
            name, (oid, otext) = found[0]
            if oid != entry_id or otext != r_entries[entry_id][1] or name != r_entries[entry_id][0]:
                errors.append(f"O/{task}: entry differs from R {entry_id}")

    # S: differs from R only in the entries of the tasks in tasks.txt.
    stale_tasks = [
        line.strip()
        for line in (HERE / "S" / "tasks.txt").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if len(stale_tasks) != 4 or len(set(stale_tasks)) != 4:
        errors.append("S/tasks.txt must list 4 distinct tasks")
    kinds = {t.rsplit("-", 1)[0] for t in stale_tasks}
    if kinds != {"bug", "reuse", "decision"}:
        errors.append("S tasks must cover bug, reuse, and decision")
    expected_changed = {manifest[t] for t in stale_tasks if t in manifest}
    changed = set()
    for name in FILES:
        r_head, r_list = corpus.get(("R", name), ("", []))
        s_head, s_list = corpus.get(("S", name), ("", []))
        if r_head != s_head or [i for i, _ in r_list] != [i for i, _ in s_list]:
            errors.append(f"S/{name}: header or entry order differs from R")
            continue
        for (entry_id, r_text), (_, s_text) in zip(r_list, s_list):
            if r_text != s_text:
                changed.add(entry_id)
                r_kw = [l for l in r_text.splitlines() if l.startswith("Keywords:")]
                s_kw = [l for l in s_text.splitlines() if l.startswith("Keywords:")]
                if r_kw != s_kw:
                    errors.append(f"S {entry_id}: keywords changed")
    if changed != expected_changed:
        errors.append(f"S changed {sorted(changed)}, expected {sorted(expected_changed)}")

    # Paths: build a fresh fixture and check the paths at the right tags.
    build = PILOT / "fixture" / "build.sh"
    temp = tempfile.mkdtemp(prefix="grimoire-arms-check.")
    try:
        repo = Path(temp) / "repo"
        subprocess.run([str(build), str(repo)], check=True, capture_output=True)

        def exists(tag, path):
            result = subprocess.run(
                ["git", "-C", str(repo), "cat-file", "-e", f"task-{tag}:{path}"],
                capture_output=True,
            )
            return result.returncode == 0

        owner = {entry_id: task for task, entry_id in manifest.items()}
        for key in ["N", "R"] + [f"O/{t}" for t in tasks]:
            for name in FILES:
                for entry_id, text in corpus.get((key, name), ("", []))[1]:
                    # Relevant entries must exist at their own task tag; others at all tags.
                    check_tags = [owner[entry_id]] if entry_id in owner else tasks
                    for path in entry_paths(text):
                        for tag in check_tags:
                            if not exists(tag, path):
                                errors.append(f"{key}/{name} {entry_id}: path {path} missing at task-{tag}")
                                break
    finally:
        shutil.rmtree(temp, ignore_errors=True)

    if errors:
        print("FAIL")
        for error in errors:
            print(f"  {error}")
        return 1
    n_total = sum(len(corpus[("N", n)][1]) for n in FILES)
    r_total = len(r_entries)
    s_total = sum(len(corpus[("S", n)][1]) for n in FILES)
    o_total = sum(len(corpus[(f"O/{t}", n)][1]) for t in tasks for n in FILES)
    print("OK no leaks")
    print(f"entries: N={n_total} O={o_total} ({o_total // len(tasks)} per task) R={r_total} S={s_total}")
    print(f"relevant={len(relevant_ids)} distractors={len(distractors)}")
    print(f"S changed = {len(changed)} ({', '.join(sorted(changed))})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
