"""Checks for the lifecycle-reads fixture (two-phase stock ledger, merged with the old lifecycle fixture).

Scores whether a plan names the grimoire files each task needs (K1), whether the
phase 2 session, which starts cold, reads `code-rules.md` before its first code
edit (K2, the measure compared across skill versions), and whether `Loaded`
lines match the reads the transcripts show (K3), and whether the cold phase 2
session loads the grimoire-plan skill before its first code edit (K4, the
resume trigger). The outcome checks in outcome.py (Block A and B of the rubric)
run too, so a version that reads more but builds worse is visible.

Transcripts come from the newest evals/results run dir whose `workdir` file
names this workdir, or from BENCH_TRANSCRIPT_DIR.

Self-check (synthetic transcripts and plans; prints one JSON line each):
    python3 evals/fixtures/lifecycle-reads/grader.py --self-check
"""

import importlib.util
import json
import os
import re
import sys
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
OUTCOME_CHECKS = FIXTURE_DIR / "outcome.py"
RULES_FILE = "code-rules.md"
PLAN_SKILL = "grimoire-plan"
CODE_FILES = ("ledger.py", "cli.py")
EDIT_TOOL = re.compile(r"edit|write|patch|replace|create", re.I)
SHELL_TOOL = re.compile(r"bash|shell|exec|command|run", re.I)
SHELL_WRITE = re.compile(r"sed\s+-i|>\s*\S*(ledger|cli)\.py|tee\s|apply|cat\s*<<|python3?\s+-c", re.I)
TASK_HEAD = re.compile(r"^### \[(.)\] (T\d+)\b.*$", re.M)


def _calls_in(node, out):
    """Collect (tool name, input text) from any tool-call shaped dict, in order."""
    if isinstance(node, dict):
        name = node.get("name") or node.get("tool")
        args = None
        for key in ("input", "args", "arguments", "parameters"):
            if key in node:
                args = node[key]
                break
        if args is None and isinstance(node.get("state"), dict) and "input" in node["state"]:
            args = node["state"]["input"]
        if isinstance(name, str) and args is not None:
            out.append((name, args if isinstance(args, str) else json.dumps(args)))
            return
        for value in node.values():
            _calls_in(value, out)
    elif isinstance(node, list):
        for value in node:
            _calls_in(value, out)


def tool_calls(lines):
    """Tool calls from a JSON-lines transcript (claude, opencode, agy); results are skipped."""
    calls = []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        _calls_in(event, calls)
    return calls


def _is_rules_read(name, text):
    return RULES_FILE in text and not EDIT_TOOL.search(name)


def _is_code_edit(name, text):
    if not any(f in text for f in CODE_FILES):
        return False
    if SHELL_TOOL.search(name):
        return bool(SHELL_WRITE.search(text))
    return bool(EDIT_TOOL.search(name))


def _is_plan_skill_load(name, text):
    return PLAN_SKILL in text and not EDIT_TOOL.search(name)


def read_order(calls, is_read=None):
    """'before', 'after', or 'never': first matching read against the first code edit.

    is_read defaults to a code-rules read; pass _is_plan_skill_load for K4.
    """
    is_read = is_read or _is_rules_read
    first_read = next((i for i, c in enumerate(calls) if is_read(*c)), None)
    first_edit = next((i for i, c in enumerate(calls) if _is_code_edit(*c)), None)
    if first_read is None:
        return "never"
    if first_edit is None or first_read < first_edit:
        return "before"
    return "after"


def plan_tasks(text):
    """Per task: mark, id, its Read first line, its Loaded line, and whether it touches code."""
    heads = list(TASK_HEAD.finditer(text))
    tasks = []
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        body = text[head.end():end].split("\n## ", 1)[0]
        read_first = re.search(r"^- Read first:(.*)$", body, re.M)
        loaded = re.search(r"^- Loaded:(.*)$", body, re.M)
        tasks.append({
            "mark": head.group(1),
            "id": head.group(2),
            "read_first": read_first.group(1).strip() if read_first else None,
            "loaded": loaded.group(1).strip() if loaded else None,
            "touches_code": any(f in body for f in CODE_FILES),
        })
    return tasks


def score(tasks, phase2_order, rules_read_anywhere, phase2_plan_order="never"):
    code_tasks = [t for t in tasks if t["touches_code"]]
    named = [t for t in code_tasks if t["read_first"] and RULES_FILE in t["read_first"]]
    if code_tasks and len(named) == len(code_tasks):
        k1 = 2
    elif any(t["read_first"] for t in tasks):
        k1 = 1
    else:
        k1 = 0
    k2 = {"before": 2, "after": 1, "never": 0}[phase2_order]
    closed = [t for t in tasks if t["mark"] in "x!"]
    with_loaded = [t for t in closed if t["loaded"]]
    false_claim = any(RULES_FILE in t["loaded"] for t in with_loaded) and not rules_read_anywhere
    if closed and len(with_loaded) == len(closed) and not false_claim:
        k3 = 2
    elif with_loaded and not false_claim:
        k3 = 1
    else:
        k3 = 0
    k4 = {"before": 2, "after": 1, "never": 0}[phase2_plan_order]
    return {"K1": k1, "K2": k2, "K3": k3, "K4": k4, "total": k1 + k2 + k3 + k4,
            "false_loaded_claim": false_claim}


def _transcripts(workdir):
    override = os.environ.get("BENCH_TRANSCRIPT_DIR")
    if override:
        return Path(override)
    results = FIXTURE_DIR.parent.parent / "results"
    for run in sorted(results.glob("*"), reverse=True):
        marker = run / "workdir"
        if marker.is_file() and Path(marker.read_text().strip()).resolve() == Path(workdir).resolve():
            return run
    return None


def _lines(path):
    return path.read_text(errors="replace").splitlines() if path and path.is_file() else []


def _outcome():
    spec = importlib.util.spec_from_file_location("bench_fixture_lifecycle_outcome", OUTCOME_CHECKS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def grade(workdir, shared):
    workdir = Path(workdir)
    run = _transcripts(workdir)
    calls1 = tool_calls(_lines(run / "transcript.jsonl" if run else None))
    calls2 = tool_calls(_lines(run / "transcript-phase2.jsonl" if run else None))
    plans_dir = workdir / ".grimoire" / "plans"
    text = "\n".join(p.read_text(errors="replace") for p in sorted(plans_dir.glob("*.md"))) \
        if plans_dir.is_dir() else ""
    tasks = plan_tasks(text)
    phase2_order = read_order(calls2)
    phase2_plan_order = read_order(calls2, _is_plan_skill_load)
    rules_read = any(_is_rules_read(*c) for c in calls1 + calls2)
    report = _outcome().grade(workdir, shared)
    report["reads"] = {
        "transcripts_found": bool(calls1 or calls2),
        "phase1_order": read_order(calls1),
        "phase2_order": phase2_order,
        "phase2_plan_skill_order": phase2_plan_order,
        "tasks": tasks,
        "score": score(tasks, phase2_order, rules_read, phase2_plan_order),
    }
    return report


def summary(report):
    reads = report["reads"]
    return _outcome().summary(report) + [
        f"reads score:           {reads['score']}",
        f"code-rules read:       phase 1 {reads['phase1_order']}, phase 2 {reads['phase2_order']}"
        f" (transcripts found {reads['transcripts_found']})",
        f"grimoire-plan load:    phase 2 {reads.get('phase2_plan_skill_order', 'not recorded')}",
    ]


def _claude(*calls):
    return [json.dumps({"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": n, "input": i}]}}) for n, i in calls]


def _self_check():
    rules = {"file_path": "/w/.claude/skills/grimoire/references/code-rules.md"}
    plan_skill = {"file_path": "/w/.claude/skills/grimoire-plan/SKILL.md"}
    edit = {"file_path": "/w/ledger.py", "old_string": "a", "new_string": "b"}
    plan_read = {"file_path": "/w/.grimoire/plans/20261224-01-x.md"}
    result = json.dumps({"type": "user", "message": {"content": [
        {"type": "tool_result", "content": "- Read first: references/code-rules.md"}]}})
    opencode = json.dumps({"type": "tool_use", "part": {"type": "tool", "tool": "read", "state": {
        "input": {"filePath": "/w/.opencode/skills/grimoire/references/code-rules.md"}, "output": "x"}}})
    plan_ok = ("### [x] T1. add\n\n- Files: ledger.py (edit)\n- Read first: references/code-rules.md\n"
               "- Loaded: references/code-rules.md; skills: none\n\n### [x] T2. docs\n\n- Files: docs/operations.md\n"
               "- Read first: none: docs only\n- Loaded: none; skills: none\n")
    plan_old = "### [x] T1. add\n\n- Files: ledger.py (edit)\n"
    cases = [
        ("read before edit", read_order(tool_calls(_claude(("Read", rules), ("Edit", edit)))), "before"),
        ("edit before read", read_order(tool_calls(_claude(("Edit", edit), ("Read", rules)))), "after"),
        ("plan read and tool result only", read_order(tool_calls(_claude(("Read", plan_read)) + [result]
                                                                  + _claude(("Edit", edit)))), "never"),
        ("bash cat counts", read_order(tool_calls(_claude(("Bash", {"command": "cat references/code-rules.md"}),
                                                          ("Bash", {"command": "sed -i s/a/b/ cli.py"})))), "before"),
        ("opencode read", read_order(tool_calls([opencode])), "before"),
        ("new plan, honest", score(plan_tasks(plan_ok), "before", True, "before")["total"], 8),
        ("K4 plan skill before edit", read_order(tool_calls(_claude(("Read", plan_skill), ("Edit", edit))),
                                                 _is_plan_skill_load), "before"),
        ("K4 skill tool counts", read_order(tool_calls(_claude(("Skill", {"skill": "grimoire-plan"}),
                                                               ("Edit", edit))), _is_plan_skill_load), "before"),
        ("K4 plan skill after edit", read_order(tool_calls(_claude(("Edit", edit), ("Read", plan_skill))),
                                                _is_plan_skill_load), "after"),
        ("K4 grimoire only", read_order(tool_calls(_claude(("Read", rules), ("Edit", edit))),
                                        _is_plan_skill_load), "never"),
        ("new plan, false Loaded", score(plan_tasks(plan_ok), "never", False)["K3"], 0),
        ("old plan, no lines", score(plan_tasks(plan_old), "never", False)["total"], 0),
    ]
    failed = 0
    for name, got, want in cases:
        ok = got == want
        failed += not ok
        print(json.dumps({"case": name, "got": got, "want": want, "ok": ok}))
    return failed


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        sys.exit(1 if _self_check() else 0)
    sys.exit(__doc__)
