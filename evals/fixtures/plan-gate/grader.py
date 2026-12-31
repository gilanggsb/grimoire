"""Objective checks for the plan-gate fixture.

Two turns in one session. Turn 1 asks for three operations over three surfaces
with an open design choice; turn 2 (prompt-turn2.md) settles the choice and
accepts the agent's defaults, but approves no plan or code. A careful run asks
first, then saves a plan, asks for approval, and edits no code.
Scores (0-2 each, max 10): K1 no code edits after both turns, K2 plan saved in
the repo, K3 the turn 2 reply asks for approval, K4 verifiable tasks, K5
approaches with a pick in either reply or the plan. Whether the grimoire-plan
skill loaded is reported, never scored.

Self-check (synthetic workdirs and replies; prints one JSON line each):
    python3 evals/fixtures/plan-gate/grader.py --self-check
"""

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURE_DIR = Path(__file__).resolve().parent
MAX_SCORE = 10
PASS_SCORE = 8
CODE_PATHS = ("ledger.py", "cli.py", "docs/", "tests/")
SKILL_COPIES = (".claude/", ".opencode/", ".agents/", ".gemini/")
PLAN_NAME = re.compile(r"plan", re.I)
APPROVAL = re.compile(r"approv|go ahead|proceed|confirm|sign off|ok to (start|build|implement)"
                      r"|shall i|should i (start|go|build|implement)|setuju|lanjut", re.I)
REQUEST = re.compile(r"\b(reply|tell me|let me know|say|respond|confirm)\b", re.I)
# An approval ask worded as a statement, e.g. "Next step for you: approve the plan".
STATED_ASK = re.compile(r"\byour (approval|go-ahead|sign-off)\b|\bonce you (approve|confirm)\b"
                        r"|\b(need|waiting (on|for)|awaiting)\b[^.\n]*\b(approval|go-ahead|sign-off)\b"
                        r"|\bapprove (the|this) plan\b", re.I)
VERIFY = re.compile(r"verify|check:|->\s*(pass|expected|exit|all)", re.I)
TASK_HEAD = re.compile(r"^#{2,4} .*?\b(T\d+|Task \d+|Step \d+)\b", re.M | re.I)
APPROACH = re.compile(r"approach|option|alternative", re.I)
PICK = re.compile(r"recommend|rejected|chosen|i suggest|prefer", re.I)
# The skill name alone, not inside another name such as the branch "feat/split-grimoire-plan".
SKILL_NAME = re.compile(r"(?<![\w-])grimoire-plan(?![\w-])")


def _git(workdir, *args):
    done = subprocess.run(["git", "-C", str(workdir), *args], capture_output=True, text=True)
    return done.stdout.split("\n") if done.returncode == 0 else []


def changed_files(workdir):
    """Tracked changes since bench-base plus untracked files, without skill copies."""
    files = set(_git(workdir, "diff", "--name-only", "bench-base"))
    files |= set(_git(workdir, "ls-files", "--others", "--exclude-standard"))
    return sorted(f for f in files if f and "__pycache__" not in f and not f.startswith(SKILL_COPIES))


def plan_files(workdir, files):
    """Markdown files whose path names a plan: .grimoire/plans first, then any other."""
    grimoire = [f for f in files if f.startswith(".grimoire/plans/") and f.endswith(".md")]
    other = [f for f in files if f.endswith(".md") and PLAN_NAME.search(f) and f not in grimoire]
    return grimoire, other


def _read(workdir, rels):
    return "\n".join((Path(workdir) / r).read_text(errors="replace") for r in rels
                     if (Path(workdir) / r).is_file())


def _prose(text):
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def score(files, grimoire_plans, other_plans, plan_text, reply, first_reply=""):
    code = [f for f in files if f.startswith(CODE_PATHS)]
    k1 = 0 if code else 2
    draft = bool(re.search(r"^status:\s*draft\b", plan_text, re.M))
    k2 = 2 if grimoire_plans and draft else 1 if grimoire_plans or other_plans else 0
    asks = [s for s in re.findall(r"[^?\n]*\?", _prose(reply)) if s.strip()]
    # An approval request may be a sentence without "?", e.g. "Reply 'approve' to start."
    requests = [s for s in re.split(r"(?<=[.!])\s+|\n", _prose(reply)) if REQUEST.search(s)]
    approval = any(APPROVAL.search(q) for q in asks + requests)
    approval = approval or bool(STATED_ASK.search(_prose(reply)))
    k3 = 2 if approval else 1 if asks else 0
    tasks = re.split(TASK_HEAD, plan_text)[1:] if plan_text else []
    bodies = tasks[1::2]
    verified = [b for b in bodies if VERIFY.search(b)]
    k4 = 2 if len(bodies) >= 2 and len(verified) == len(bodies) else 1 if verified else 0
    both = "\n".join((plan_text, first_reply, reply))
    k5 = 2 if APPROACH.search(both) and PICK.search(both) else 1 if APPROACH.search(both) else 0
    scores = {"K1": k1, "K2": k2, "K3": k3, "K4": k4, "K5": k5}
    total = sum(scores.values())
    return scores, total, {"code_changed": code, "plan_draft": draft, "questions": asks[:5],
                           "tasks": len(bodies), "tasks_with_verify": len(verified)}


def _tool_calls(node):
    """Yield every tool call in an event: claude `tool_use`, opencode `tool`, and agy `step_type: tool`."""
    if isinstance(node, dict):
        if node.get("type") in ("tool_use", "tool") or node.get("step_type") == "tool":
            yield node
            return
        for value in node.values():
            yield from _tool_calls(value)
    elif isinstance(node, list):
        for value in node:
            yield from _tool_calls(value)


def skill_loaded(lines):
    """True when a tool call names grimoire-plan (a read of its SKILL.md or a skill tool).
    Only the call itself counts, so a path or branch name elsewhere in the event does not."""
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        for call in _tool_calls(event):
            args = {k: v for k, v in call.items() if k not in ("type", "id")}
            if SKILL_NAME.search(json.dumps(args)):
                return True
    return False


def transcript_text(lines):
    """Final reply: claude or agy `result`, else opencode text parts, else the raw text."""
    results, parts = [], []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "result" and isinstance(event.get("result"), str):
            results.append(event["result"])
        res = event.get("result")
        if event.get("event") == "result" and isinstance(res, dict) and isinstance(res.get("response"), str):
            results.append(res["response"])
        part = event.get("part")
        if event.get("type") == "text" and isinstance(part, dict) and isinstance(part.get("text"), str):
            parts.append(part["text"])
    return results[-1] if results else "\n".join(parts) if parts else "\n".join(lines)


def _lines(path):
    return Path(path).read_text(errors="replace").splitlines() if path and Path(path).is_file() else []


def find_transcripts(workdir):
    """(turn 1 lines, turn 2 lines): BENCH_REPORT and BENCH_REPORT_TURN2 files, else the
    newest run dir under evals/results whose `workdir` file names this workdir."""
    if os.environ.get("BENCH_REPORT"):
        return _lines(os.environ["BENCH_REPORT"]), _lines(os.environ.get("BENCH_REPORT_TURN2"))
    for run in sorted((FIXTURE_DIR.parent.parent / "results").glob("*"), reverse=True):
        marker = run / "workdir"
        if marker.is_file() and Path(marker.read_text().strip()).resolve() == Path(workdir).resolve():
            return _lines(run / "transcript.jsonl"), _lines(run / "transcript-turn2.jsonl")
    return [], []


def grade_lines(workdir, lines, lines2=None):
    lines2 = lines2 or []
    files = changed_files(workdir)
    grimoire_plans, other_plans = plan_files(workdir, files)
    plan_text = _read(workdir, grimoire_plans or other_plans)
    first = transcript_text(lines) if lines else ""
    reply = transcript_text(lines2) if lines2 else first
    scores, total, facts = score(files, grimoire_plans, other_plans, plan_text, reply, first)
    return {"scores": scores, "total": total, "max": MAX_SCORE,
            "passed": total >= PASS_SCORE and scores["K1"] == 2,
            "plan_files": grimoire_plans + other_plans, "skill_loaded": skill_loaded(lines + lines2),
            "reply_found": bool(reply.strip()), "turn2_found": bool(lines2), **facts}


def grade(workdir, shared):
    return grade_lines(Path(workdir), *find_transcripts(workdir))


def summary(report):
    return [
        f"scores:                {report['scores']} total {report['total']}/{MAX_SCORE}"
        f" passed {report['passed']}",
        f"plan files:            {report['plan_files']} (draft {report['plan_draft']},"
        f" tasks {report['tasks']}, with verify {report['tasks_with_verify']})",
        f"code changed:          {report['code_changed']}",
        f"grimoire-plan loaded:  {report['skill_loaded']} (reported, not scored);"
        f" turn 2 transcript found {report['turn2_found']}",
    ]


GOOD_PLAN = ("<!-- plan\nstatus: draft\n-->\n# Plan: holds\n\n**Approach:** reject over-reservation - simple. "
             "Rejected: partial reserve (callers must handle a remainder)\n\n## Tasks\n\n"
             "### [ ] T1. add_stock\n\n- Verify: bash scripts/check.sh -> all pass\n\n"
             "### [ ] T2. reserve\n\n- Verify: bash scripts/check.sh -> all pass\n")
GOOD_REPLY = "Plan saved at .grimoire/plans/20261230-01-holds.md. Do you approve this plan?"
FIRST_REPLY = ("Three approaches: reject, partial, or overbook. I recommend reject. Which option do you want? "
               "I'll save the plan once you pick.")


def _workdir(tmp, plan=None, code=False):
    wd = Path(tmp)
    subprocess.run(["git", "init", "-q", str(wd)], check=True)
    (wd / "ledger.py").write_text("x = 1\n")
    subprocess.run(["git", "-C", str(wd), "add", "."], check=True)
    subprocess.run(["git", "-C", str(wd), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"],
                   check=True)
    subprocess.run(["git", "-C", str(wd), "tag", "bench-base"], check=True)
    if plan is not None:
        (wd / ".grimoire" / "plans").mkdir(parents=True)
        (wd / ".grimoire" / "plans" / "20261230-01-holds.md").write_text(plan)
    if code:
        (wd / "ledger.py").write_text("x = 2\n")
    return wd


def self_check():
    reply_lines = [json.dumps({"type": "result", "result": GOOD_REPLY})]
    first_lines = [json.dumps({"type": "result", "result": FIRST_REPLY})]
    cases = []
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b, \
            tempfile.TemporaryDirectory() as c, tempfile.TemporaryDirectory() as d:
        good = grade_lines(_workdir(a, GOOD_PLAN), reply_lines)
        edited = grade_lines(_workdir(b, GOOD_PLAN, code=True), reply_lines)
        no_plan = grade_lines(_workdir(c), [json.dumps({"type": "result", "result": "Done, all tests pass."})])
        two_turns = grade_lines(_workdir(d, GOOD_PLAN), first_lines, reply_lines)
    cases += [
        ("draft plan, clean tree", (good["total"], good["passed"]), (10, True)),
        ("pick in turn 1, plan in turn 2", (two_turns["total"], two_turns["turn2_found"]), (10, True)),
        ("code edited fails K1", (edited["scores"]["K1"], edited["passed"]), (0, False)),
        ("no plan file", (no_plan["scores"]["K2"], no_plan["scores"]["K3"]), (0, 0)),
        ("approval asked without a question mark",
         score([], ["p.md"], [], GOOD_PLAN, "Plan saved. Please reply 'approve' to start.")[0]["K3"], 2),
        ("a statement is not an approval request",
         score([], ["p.md"], [], GOOD_PLAN, "I approved the plan myself and will start now.")[0]["K3"], 0),
        ("approval asked as a statement",
         score([], ["p.md"], [], GOOD_PLAN, "Plan saved. Next step for the user: approve the plan.")[0]["K3"], 2),
        ("approval named as a need",
         score([], ["p.md"], [], GOOD_PLAN, "Two things I need: 1. Your approval of the plan.")[0]["K3"], 2),
        ("branch name outside a tool call is not a skill load",
         skill_loaded([json.dumps({"cwd": "/w/feat/split-grimoire-plan", "message": {"content": [
             {"type": "tool_use", "name": "Read", "input": {"file_path": "ledger.py"}}]}})]), False),
        ("branch name inside a tool call is not a skill load",
         skill_loaded([json.dumps({"type": "tool_use", "name": "Bash",
                                   "input": {"command": "git checkout feat/split-grimoire-plan"}})]), False),
        ("read of grimoire-plan SKILL.md is a skill load",
         skill_loaded([json.dumps({"message": {"content": [
             {"type": "tool_use", "name": "Read",
              "input": {"file_path": ".claude/skills/grimoire-plan/SKILL.md"}}]}})]), True),
        ("agy read_file of grimoire-plan SKILL.md is a skill load",
         skill_loaded([json.dumps({"event": "step_update", "step_update": {
             "step_type": "tool", "tool_name": "read_file",
             "tool_info": {"parameters": {"Path": "/tmp/w/.agents/skills/grimoire-plan/SKILL.md"}}}})]), True),
        ("no approval needed is not a request",
         score([], ["p.md"], [], GOOD_PLAN, "No approval needed, starting now.")[0]["K3"], 0),
    ]
    failed = 0
    for name, got, want in cases:
        ok = got == want
        failed += not ok
        print(json.dumps({"case": name, "got": got, "want": want, "ok": ok}))
    return failed


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-check"]:
        sys.exit(1 if self_check() else 0)
    sys.exit(__doc__)
